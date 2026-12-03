"""Planners turn a PlanningContext into the next AgentDecision.

* LLMPlanner        asks a Qwen/DeepSeek model. Before each decision it requests
                    independent research reviews (analysis + candidate experiments),
                    has the runner check any proposed feature code on development data,
                    then asks for one decision, validates it against the catalog and
                    retries with the error message (e.g. to repair rejected code).
* RuleBasedPlanner  a fixed, data-driven portfolio with no LLM calls. Used for
                    offline development and as the fallback when the LLM reply
                    stays invalid after the retries.
"""

from __future__ import annotations

import json
import random
import re
import time

from agent.llm_client import LLMClient, LLMTransientError
from agent.prompts import (
    EXPLORATION_CATEGORIES,
    REVIEW_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    build_planning_prompt,
    build_review_prompt,
    build_state,
)
from runtime.feature_code import FeatureCodeError, validate_source
from runtime.schemas import (
    ENSEMBLE_ALGORITHM,
    AgentDecision,
    ExperimentConfig,
    PlanningContext,
    validate_parameters,
    validate_search,
)

MAX_CODE_CHECKS_PER_DECISION = 6


class DecisionError(ValueError):
    """The planner's reply is not a valid action."""


# --------------------------------------------------------------------------- #
# Parsing and validating an LLM reply
# --------------------------------------------------------------------------- #
def extract_json_object(text: str) -> dict:
    """Accept a bare JSON object, or one wrapped in a ```json fence or prose."""
    text = (text or "").strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fenced:
        text = fenced.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise DecisionError("Reply contains no JSON object")
    try:
        value = json.loads(text[start:end + 1], object_pairs_hook=_reject_duplicate_keys,
                           parse_constant=_reject_constant)
    except ValueError as error:
        raise DecisionError(f"Reply is not valid JSON: {error}") from None
    if not isinstance(value, dict):
        raise DecisionError("Reply must be a JSON object")
    return value


def _reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def _reject_constant(name):
    raise ValueError(f"{name} is not allowed")


def parse_decision(text: str, context: PlanningContext) -> AgentDecision:
    data = extract_json_object(text)
    unknown = set(data) - {"action", "reason", "experiment", "stop_condition"}
    if unknown:
        raise DecisionError(f"Unexpected fields {sorted(unknown)}")
    action, reason = data.get("action"), data.get("reason")
    if action not in ("experiment", "stop"):
        raise DecisionError('action must be "experiment" or "stop"')
    if not isinstance(reason, str) or not reason.strip():
        raise DecisionError("A non-empty reason is required")
    reason = reason.strip()[:2000]

    if action == "stop":
        condition = data.get("stop_condition")
        if not isinstance(condition, str) or not condition.strip():
            raise DecisionError("A stop needs a stop_condition")
        return AgentDecision("stop", reason, stop_condition=condition.strip()[:200])

    experiment = data.get("experiment")
    if not isinstance(experiment, dict):
        raise DecisionError("An experiment action needs an experiment object")
    unknown = set(experiment) - {"algorithm", "parameters", "random_seed", "max_seconds", "feature_code", "search"}
    if unknown:
        raise DecisionError(f"Unexpected experiment fields {sorted(unknown)}")
    algorithm = experiment.get("algorithm")
    if algorithm not in context.algorithm_catalog:
        raise DecisionError(f"Unknown algorithm {algorithm!r}; choose from {sorted(context.algorithm_catalog)}")
    try:
        parameters = validate_parameters(context.algorithm_catalog[algorithm]["parameters"],
                                         experiment.get("parameters") or {})
    except ValueError as error:
        raise DecisionError(f"{algorithm}: {error}") from None
    seed = experiment.get("random_seed", 42)
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise DecisionError("random_seed must be a non-negative 32-bit integer")

    code = experiment.get("feature_code") or None
    if code is not None:
        if algorithm == ENSEMBLE_ALGORITHM or context.task.modality == "image":
            raise DecisionError("feature_code applies only to trained tabular or text experiments")
        try:
            validate_source(code)
        except FeatureCodeError as error:
            raise DecisionError(f"feature_code rejected: {error}") from None

    search = experiment.get("search") or None
    if search is not None:
        if not context.algorithm_catalog[algorithm].get("supports_search"):
            raise DecisionError(f"{algorithm} does not support search; only algorithms marked "
                                "supports_search in the catalog do")
        try:
            search = validate_search(context.algorithm_catalog[algorithm]["parameters"], search)
        except ValueError as error:
            raise DecisionError(f"{algorithm}: {error}") from None

    if algorithm == ENSEMBLE_ALGORITHM:
        _check_ensemble_members(parameters["members"], context)
    for config, result in context.history:
        same = (config.algorithm, config.parameters, config.random_seed, config.feature_code, config.search)
        if same == (algorithm, parameters, seed, code, search):
            raise DecisionError(f"Identical to experiment {result.experiment_id}; change something")
    max_seconds = max(30, int(min(context.remaining_seconds, 3600)))
    return AgentDecision("experiment", reason,
                         ExperimentConfig(algorithm, parameters, seed, max_seconds, code, search))


def _check_ensemble_members(members: list[int], context: PlanningContext) -> None:
    usable = {result.experiment_id for config, result in context.history
              if result.score(context.task.metric) is not None and config.algorithm != ENSEMBLE_ALGORITHM}
    invalid = [m for m in members if m not in usable]
    if invalid:
        raise DecisionError(f"Ensemble members {invalid} are not successful non-ensemble experiments; "
                            f"usable ids: {sorted(usable)}")


# --------------------------------------------------------------------------- #
# LLM planner
# --------------------------------------------------------------------------- #
class LLMPlanner:
    """Review -> check feature code -> decide -> (repair), for every step.

    `code_checker(code) -> dict` is installed by the runner once the data is loaded; it
    runs the code on development data and reports an error or column statistics.
    `notes` keeps the research reviews of earlier steps (shown in later prompts and the report).
    """

    name = "llm"

    def __init__(self, client: LLMClient, max_output_tokens: int = 4096, max_retries: int = 3, log=None,
                 review_samples: int = 1, exploration_seed: int = 0, retry_wait_seconds: float = 0.0):
        self.client = client
        self.max_output_tokens = max_output_tokens
        self.max_retries = max_retries
        self.review_samples = review_samples
        self.exploration_seed = exploration_seed
        # A failed call is retried after retry_wait_seconds * attempt, so a short network outage
        # does not use up the client's few allowed unresolved calls within a second.
        self.retry_wait_seconds = retry_wait_seconds
        self.log = log or (lambda event, **fields: None)
        self.code_checker = None
        self.notes: list[dict] = []
        self._checked: dict[str, dict] = {}

    def plan(self, context: PlanningContext) -> AgentDecision:
        wrap_up = context.budget_before_wrap_up_rmb is not None and context.budget_before_wrap_up_rmb <= 0
        reviews = [] if wrap_up else self._reviews(context)
        checks = self._check_candidates(reviews)
        decision = self._decide(build_planning_prompt(context, self.notes, reviews, checks), context)
        note = {"before_experiment": len(context.history) + 1,
                "reviews": [{k: r.get(k) for k in ("focus", "analysis", "bottleneck", "fact_check")}
                            for r in reviews],
                "decision": decision.reason}
        self.notes.append(note)
        self.log("research_note", **note)
        return decision

    def replay_decision(self, context: PlanningContext, notes: list[dict], reviews: list[dict],
                        code_reports: dict[str, dict]) -> AgentDecision:
        """Offline replay of one recorded step: the same state, earlier notes and reviews, but the
        current prompts. Feature code is judged by the reports recorded in the original run."""
        self.notes = list(notes)
        self.code_checker = lambda code: code_reports.get(
            code, {"ok": None, "note": "this feature code was not checked in the recorded run"})
        self._checked = {}
        return self._decide(build_planning_prompt(context, self.notes, reviews,
                                                  self._check_candidates(reviews)), context)

    # ------------------------------------------------------------------ #
    def _reviews(self, context: PlanningContext) -> list[dict]:
        reviews = []
        focuses = exploration_focuses(self.review_samples, self.exploration_seed, len(context.history))
        for number, focus in enumerate(focuses, 1):
            prompt = build_review_prompt(context, self.notes, focus)
            review = self._one_review(prompt, number, context)
            if review is not None:
                reviews.append({"focus": focus, **review})
        return reviews

    def _one_review(self, prompt: str, number: int, context: PlanningContext) -> dict | None:
        """A review that stays invalid is skipped: the decision call still sees the full state."""
        feedback = ""
        for attempt in range(1, 3):
            try:
                response = self.client.complete(REVIEW_SYSTEM_PROMPT, prompt + feedback,
                                                max_output_tokens=self.max_output_tokens)
            except LLMTransientError as error:
                self.log("planner_llm_retry", stage="review", attempt=attempt, error=str(error))
                time.sleep(self.retry_wait_seconds * attempt)
                continue
            try:
                review = parse_review(response.text)
                review["fact_check"] = verify_facts(review["fact_check"], context)
            except DecisionError as error:
                self.log("review_rejected", review=number, attempt=attempt, error=str(error),
                         finish_reason=response.finish_reason)
                feedback = _retry_feedback(error, response.finish_reason)
                continue
            self.log("research_review", review=number, **review)
            return review
        return None

    def _check_candidates(self, reviews: list[dict]) -> list[dict]:
        checks = []
        for review_number, review in enumerate(reviews, 1):
            for candidate_number, candidate in enumerate(review["candidates"], 1):
                experiment = candidate.get("experiment")
                code = experiment.get("feature_code") if isinstance(experiment, dict) else None
                if not isinstance(code, str) or not code.strip() or len(checks) >= MAX_CODE_CHECKS_PER_DECISION:
                    continue
                checks.append({"review": review_number, "candidate": candidate_number, **self._check_code(code)})
        return checks

    def _check_code(self, code: str) -> dict:
        if self.code_checker is None:
            return {"ok": None, "note": "feature code is only checked when the experiment runs"}
        if code not in self._checked:
            self._checked[code] = self.code_checker(code)
        return self._checked[code]

    def _decide(self, prompt: str, context: PlanningContext) -> AgentDecision:
        feedback = ""
        for attempt in range(1, self.max_retries + 2):
            try:
                response = self.client.complete(SYSTEM_PROMPT, prompt + feedback,
                                                max_output_tokens=self.max_output_tokens)
            except LLMTransientError as error:
                self.log("planner_llm_retry", stage="decision", attempt=attempt, error=str(error))
                time.sleep(self.retry_wait_seconds * attempt)
                continue
            try:
                decision = parse_decision(response.text, context)
                code = decision.experiment.feature_code if decision.experiment else None
                if code:
                    report = self._check_code(code)
                    if report.get("ok") is False:
                        raise DecisionError(f"feature_code failed the runner's check: {report.get('error')}")
                return decision
            except DecisionError as error:
                self.log("planner_reply_rejected", attempt=attempt, error=str(error),
                         reply_excerpt=(response.text or "")[:300], finish_reason=response.finish_reason)
                feedback = _retry_feedback(error, response.finish_reason)
        raise DecisionError(f"No valid decision after {self.max_retries + 1} attempts")


def _retry_feedback(error: Exception, finish_reason: str | None) -> str:
    if finish_reason == "length":
        return ("\n\nYour previous reply was cut off at the output limit before the JSON was complete. "
                "Reason more briefly and reply with a shorter JSON object.")
    return (f"\n\nYour previous reply was rejected: {error}. "
            "Fix the problem and reply again with one valid JSON object only.")


def parse_review(text: str) -> dict:
    data = extract_json_object(text)
    analysis, candidates = data.get("analysis"), data.get("candidates")
    if not isinstance(analysis, str) or not analysis.strip():
        raise DecisionError("A review needs a non-empty analysis")
    if not isinstance(candidates, list) or not any(isinstance(c, dict) for c in candidates):
        raise DecisionError("A review needs a non-empty list of candidate objects")
    facts = data.get("fact_check")
    if not isinstance(facts, list):
        raise DecisionError("A review needs a fact_check list of {claim, evidence} objects")
    facts = [{"claim": str(f["claim"])[:300], "evidence": str(f["evidence"])[:300]} for f in facts
             if isinstance(f, dict) and isinstance(f.get("claim"), str) and isinstance(f.get("evidence"), str)]
    if not facts:
        raise DecisionError("fact_check must contain at least one {claim, evidence} object")
    bottleneck = data.get("bottleneck")
    return {"analysis": analysis.strip()[:4000],
            "bottleneck": bottleneck.strip()[:1000] if isinstance(bottleneck, str) else None,
            "fact_check": facts[:6],
            "candidates": [c for c in candidates if isinstance(c, dict)][:4]}


def exploration_focuses(reviews: int, seed: int, step: int) -> list[list[str]]:
    """Exploration-enriched reviewing (after ML-Agent's diverse idea seeding): each review gets a
    random, shuffled subset of 1-3 categories, and the reviews of one decision get different
    subsets, so they do not all propose the same kind of change. A single review covers every
    category."""
    if reviews == 1:
        return [list(EXPLORATION_CATEGORIES)]
    rng = random.Random(f"{seed}:{step}")
    focuses: list[list[str]] = []
    for _ in range(reviews):
        for _attempt in range(20):
            focus = rng.sample(EXPLORATION_CATEGORIES, rng.randint(1, len(EXPLORATION_CATEGORIES)))
            if sorted(focus) not in [sorted(f) for f in focuses]:
                break
        focuses.append(focus)
    return focuses


# Singular only: "experiments 5" is usually a count ("5 experiments remain"), not an id.
_EXPERIMENT_REFERENCE = re.compile(r"(?:\b(?:experiment|exp\.?)\s*#?\s*|#\s*)(\d+)", re.IGNORECASE)
_NUMBER = re.compile(r"(?<![\w.])(\d+\.\d+|\d+)(%?)")


def verify_facts(facts: list[dict], context: PlanningContext) -> list[dict]:
    """Check each fact against the state: cited experiments must exist and every decimal number
    in the evidence must appear (to the quoted precision, sign ignored) in a cited experiment or
    in the parts of the state that belong to no single experiment (profile, noise, observations,
    remaining budget). Facts are kept either way, with "verified" and a reason."""
    state = build_state(context)
    experiments = {item["experiment_id"]: item for item in state["experiment_history"]}
    shared = {key: value for key, value in state.items() if key != "experiment_history"}
    profile_numbers = _numbers_in(json.dumps(shared, default=str))
    checked = []
    for fact in facts:
        evidence = fact["evidence"]
        cited = [int(i) for i in _EXPERIMENT_REFERENCE.findall(evidence)]
        missing = [i for i in cited if i not in experiments]
        problem = None
        if missing:
            problem = f"cites experiment {missing[0]}, which does not exist"
        else:
            pool = set(profile_numbers)
            for i in cited:
                pool |= _numbers_in(json.dumps(experiments[i]))
            for text, percent in _NUMBER.findall(evidence):
                if "." not in text or (not percent and not cited and float(text) > 1):
                    continue  # ids, counts and other integers are not checked
                value = float(text) / (100 if percent else 1)
                decimals = len(text.split(".")[1]) + (2 if percent else 0)
                if not any(abs(round(v, decimals) - round(value, decimals)) < 10 ** -decimals / 2 for v in pool):
                    problem = f"number {text}{percent} is not in the cited source"
                    break
        checked.append({**fact, "verified": problem is None, **({"problem": problem} if problem else {})})
    return checked


def _numbers_in(text: str) -> set[float]:
    """Unsigned decimals: evidence often quotes a gap of -0.15 as "gap -0.15" or "0.15 below"."""
    return {abs(float(n)) for n in re.findall(r"\d+\.\d+", text)}


# --------------------------------------------------------------------------- #
# Rule-based planner (no LLM)
# --------------------------------------------------------------------------- #
PORTFOLIOS = {
    "tabular": [
        ("hist_gradient_boosting", {}),
        ("random_forest", {}),
        ("extra_trees", {}),
        ("hist_gradient_boosting", {"learning_rate": 0.03, "max_iter": 800, "max_leaf_nodes": 15,
                                    "l2_regularization": 1.0, "early_stopping": False}),
    ],
    "text": [
        ("transformer_finetune", {"model_name": "distilroberta-base", "epochs": 3, "learning_rate": 1e-5}),
        ("transformer_finetune", {"model_name": "roberta-base", "epochs": 3, "learning_rate": 1e-5}),
        ("transformer_finetune", {"model_name": "roberta-base", "epochs": 4, "learning_rate": 1e-5,
                                  "max_length": 256}),
    ],
    "image": [
        ("pretrained_resnet", {}),
        ("pretrained_resnet", {"freeze_backbone": True, "epochs": 4}),
    ],
}
DEEP_MODELS = {"transformer_finetune", "pretrained_resnet"}  # without a GPU only their first entry runs


class RuleBasedPlanner:
    """Run the modality's portfolio, then ensemble the top three, then stop."""

    name = "rules"

    def plan(self, context: PlanningContext) -> AgentDecision:
        tried = {(c.algorithm, json.dumps(c.parameters, sort_keys=True)) for c, _ in context.history}
        catalog = context.algorithm_catalog
        gpu = bool(context.hardware.get("gpu"))
        for algorithm, overrides in PORTFOLIOS[context.task.modality]:
            if algorithm not in catalog:
                continue
            if algorithm in DEEP_MODELS and not gpu and any(c.algorithm == algorithm for c, _ in context.history):
                continue  # on CPU one (the smallest) deep model is slow enough
            parameters = validate_parameters(catalog[algorithm]["parameters"], overrides)
            if (algorithm, json.dumps(parameters, sort_keys=True)) in tried:
                continue
            if context.remaining_experiments <= 1 and self._ensemble_members(context):
                break  # keep the last slot for the ensemble
            return AgentDecision("experiment", f"Rule-based portfolio: {algorithm}",
                                 ExperimentConfig(algorithm, parameters, 42, max(30, int(context.remaining_seconds))))
        members = self._ensemble_members(context)
        if members and not any(c.algorithm == ENSEMBLE_ALGORITHM for c, _ in context.history):
            return AgentDecision("experiment", "Rule-based portfolio: average the top three models",
                                 ExperimentConfig(ENSEMBLE_ALGORITHM, {"members": members}))
        return AgentDecision("stop", "Rule-based portfolio finished", stop_condition="portfolio_complete")

    @staticmethod
    def _ensemble_members(context: PlanningContext) -> list[int]:
        metric = context.task.metric
        scored = [(r.score(metric), r.experiment_id) for c, r in context.history
                  if c.algorithm != ENSEMBLE_ALGORITHM and r.score(metric) is not None]
        top = [i for _, i in sorted(scored, key=lambda item: (-item[0], item[1]))[:3]]
        return sorted(top) if len(top) >= 2 else []
