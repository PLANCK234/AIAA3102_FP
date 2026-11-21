"""Planner parsing, the rule-based portfolio and the controller's limits and fallbacks."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from agent.controller import AgentController
from agent.llm_client import LLMBudgetExhausted, LLMCallError, LLMTransientError
from agent.planner import DecisionError, LLMPlanner, RuleBasedPlanner, extract_json_object, parse_decision
from agent.prompts import build_planning_prompt
from runtime.schemas import ExperimentConfig, ExperimentResult, PlanningContext, TaskSpec
from tools.algorithm_catalog import catalog_for_task


def task():
    return TaskSpec("tabular", "binary", "accuracy", "label", Path("secret/train.csv"),
                    Path("secret/val.csv"), Path("secret/test.csv"))


def context(history=(), remaining=5, seconds=600.0):
    return PlanningContext(task(), {"train_rows": 100}, catalog_for_task("tabular", "binary", {}, False),
                           tuple(history), remaining, seconds, None, {"gpu": False})


def experiment(algorithm="hist_gradient_boosting", **parameters):
    return json.dumps({"action": "experiment", "reason": "try it",
                       "experiment": {"algorithm": algorithm, "parameters": parameters}})


def success(i, score, algorithm="hist_gradient_boosting", **parameters):
    from runtime.schemas import validate_parameters
    from tools.algorithm_catalog import ALGORITHMS

    defaults = validate_parameters(ALGORITHMS[algorithm]["parameters"], {}) if algorithm in ALGORITHMS else {}
    config = ExperimentConfig(algorithm, {**defaults, "l2_regularization": 1.0, **parameters})
    return config, ExperimentResult("success", {"accuracy": score}, Path(f"m{i}.joblib"), 1.0, experiment_id=i)


class ScriptedClient:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.prompts = []

    def complete(self, system, prompt, *, max_output_tokens):
        self.prompts.append(prompt)
        reply = next(self.replies)
        if isinstance(reply, Exception):
            raise reply
        return SimpleNamespace(text=reply, finish_reason="stop")


def test_json_extraction_accepts_fences_and_rejects_garbage():
    assert extract_json_object('```json\n{"a": 1}\n```') == {"a": 1}
    assert extract_json_object('Sure: {"a": 1} done') == {"a": 1}
    for bad in ("no json", '{"a": NaN}', '{"a": 1, "a": 2}'):
        with pytest.raises(DecisionError):
            extract_json_object(bad)


def test_parse_decision_validates_against_catalog():
    decision = parse_decision(experiment(l2_regularization=0.5), context())
    assert decision.experiment.parameters["l2_regularization"] == 0.5
    assert decision.experiment.parameters["max_leaf_nodes"] == 31  # defaults filled in
    for bad in (experiment("unknown_algorithm"), experiment(l2_regularization=-1),
                experiment(l2_regularization=1, gamma=2),
                experiment("tfidf_logistic_regression"), '{"action": "stop", "reason": "x"}'):
        with pytest.raises(DecisionError):
            parse_decision(bad, context())


def test_duplicates_and_bad_ensemble_members_are_rejected():
    history = [success(1, 0.8)]
    with pytest.raises(DecisionError, match="Identical"):
        parse_decision(experiment(l2_regularization=1.0), context(history))
    with pytest.raises(DecisionError, match="members"):
        parse_decision(experiment("soft_voting_ensemble", members=[1, 7]), context(history))


def test_prompt_contains_feedback_but_no_paths():
    history = [success(1, 0.8), (ExperimentConfig("random_forest", {}),
                                 ExperimentResult("failed", {}, None, 2.0, "bad file secret/train.csv", 2))]
    prompt = build_planning_prompt(context(history))
    assert '"accuracy": 0.8' in prompt and "bad file" in prompt
    assert "secret" not in prompt and "train.csv" not in prompt


def test_llm_planner_retries_with_the_error_message():
    client = ScriptedClient(["not json", experiment(l2_regularization=2.0)])
    events = []
    planner = LLMPlanner(client, max_retries=1, review_samples=0,
                         log=lambda event, **fields: events.append(event))
    assert planner.plan(context()).experiment.parameters["l2_regularization"] == 2.0
    assert "rejected" in client.prompts[1] and events == ["planner_reply_rejected", "research_note"]


def test_llm_planner_retries_after_a_transient_failure():
    client = ScriptedClient([LLMTransientError("timeout"), experiment(l2_regularization=3.0)])
    events = []
    planner = LLMPlanner(client, review_samples=0, log=lambda event, **fields: events.append(event))
    assert planner.plan(context()).experiment.parameters["l2_regularization"] == 3.0
    assert events == ["planner_llm_retry", "research_note"]


def test_rule_based_planner_runs_portfolio_then_ensemble_then_stops():
    planner = RuleBasedPlanner()
    assert planner.plan(context()).experiment.algorithm == "hist_gradient_boosting"
    history = [success(1, 0.7), success(2, 0.8, l2_regularization=2.0), success(3, 0.75, l2_regularization=3.0)]
    decision = planner.plan(context(history, remaining=1))
    assert decision.experiment.algorithm == "soft_voting_ensemble"
    assert decision.experiment.parameters["members"] == [1, 2, 3]


def test_controller_limits_and_selection():
    planner = LLMPlanner(ScriptedClient([experiment(l2_regularization=2.0)]), review_samples=0)
    controller = AgentController(planner, "accuracy")
    assert controller.next_decision(context(remaining=0)).stop_condition == "max_experiments_reached"
    assert controller.next_decision(context(seconds=0)).stop_condition == "time_limit_reached"
    for config, result in (success(1, 0.8), success(2, 0.9, l2_regularization=2.0),
                           success(3, 0.9, l2_regularization=3.0)):
        controller.record(config, result)
    assert controller.best_result.experiment_id == 2  # ties keep the earlier experiment


def test_controller_stops_with_best_when_llm_budget_is_exhausted():
    planner = LLMPlanner(ScriptedClient([LLMBudgetExhausted("limit")]), review_samples=0)
    controller = AgentController(planner, "accuracy")
    controller.record(*success(1, 0.8))
    assert controller.next_decision(context(controller.history)).stop_condition == "llm_budget_exhausted"


def test_controller_falls_back_without_a_model_and_never_calls_a_failed_llm_again():
    client = ScriptedClient([LLMCallError("usage unknown")])
    controller = AgentController(LLMPlanner(client, review_samples=0), "accuracy")
    first = controller.next_decision(context())
    assert first.action == "experiment"  # the rule-based fallback keeps the run alive
    controller.record(*success(1, 0.8))
    assert controller.next_decision(context(controller.history)).stop_condition == "llm_unavailable"
    assert len(client.prompts) == 1


def test_controller_asks_the_llm_again_before_falling_back():
    bad = ["no json"] * 4  # one full round of attempts
    client = ScriptedClient(bad + [experiment(l2_regularization=5.0)])
    events = []
    controller = AgentController(LLMPlanner(client, review_samples=0), "accuracy",
                                 log=lambda event, **fields: events.append(event))
    assert controller.next_decision(context()).experiment.parameters["l2_regularization"] == 5.0
    assert "planner_retry_round" in events and "planner_fallback" not in events


def test_prompt_shows_the_wrap_up_budget():
    from dataclasses import replace
    from decimal import Decimal

    prompt = build_planning_prompt(replace(context(), budget_before_wrap_up_rmb=Decimal("-0.5")))
    assert '"llm_budget_before_wrap_up_rmb": -0.5' in prompt


def test_controller_overrules_stop_before_any_success():
    stop = json.dumps({"action": "stop", "reason": "give up", "stop_condition": "none"})
    controller = AgentController(LLMPlanner(ScriptedClient([stop]), review_samples=0), "accuracy")
    assert controller.next_decision(context()).action == "experiment"


def test_feature_code_in_a_decision_is_validated():
    code = "def transform(df):\n    return df\n"
    decision = parse_decision(json.dumps({"action": "experiment", "reason": "r", "experiment": {
        "algorithm": "hist_gradient_boosting", "feature_code": code}}), context())
    assert decision.experiment.feature_code == code
    for bad in ("import os\ndef transform(df):\n    return df", "x = 1"):
        with pytest.raises(DecisionError, match="feature_code"):
            parse_decision(json.dumps({"action": "experiment", "reason": "r", "experiment": {
                "algorithm": "hist_gradient_boosting", "feature_code": bad}}), context())


def test_planner_reviews_then_decides_and_keeps_notes():
    review = json.dumps({"analysis": "linear baseline first", "bottleneck": "unknown",
                         "fact_check": [{"claim": "no experiment has run yet", "evidence": "data profile"}],
                         "candidates": [{"idea": "baseline", "experiment": {"algorithm": "hist_gradient_boosting"}}]})
    client = ScriptedClient([review, "not json", review, experiment(l2_regularization=2.0)])
    events = []
    planner = LLMPlanner(client, review_samples=2, log=lambda event, **fields: events.append(event))
    decision = planner.plan(context())
    assert decision.experiment.parameters["l2_regularization"] == 2.0
    assert events.count("research_review") == 2 and "review_rejected" in events
    assert planner.notes[0]["reviews"][0]["analysis"] == "linear baseline first"
    focuses = [r["focus"] for r in planner.notes[0]["reviews"]]
    assert len(focuses) == 2 and sorted(focuses[0]) != sorted(focuses[1])
    assert planner.notes[0]["reviews"][0]["fact_check"][0]["verified"] is True
    assert "Research reviews for this decision" in client.prompts[-1]


def test_planner_skips_reviews_when_wrapping_up():
    from dataclasses import replace
    from decimal import Decimal

    client = ScriptedClient([experiment(l2_regularization=2.0)])
    planner = LLMPlanner(client, review_samples=2)
    planner.plan(replace(context(), budget_before_wrap_up_rmb=Decimal("-1")))
    assert len(client.prompts) == 1


def test_reviews_without_a_fact_check_are_rejected():
    from agent.planner import parse_review

    with pytest.raises(DecisionError, match="fact_check"):
        parse_review(json.dumps({"analysis": "a", "candidates": [{"idea": "x"}]}))


def test_fact_check_flags_invented_experiments_and_numbers():
    from agent.planner import verify_facts

    history = [success(1, 0.7734, l2_regularization=1.0)]
    facts = verify_facts([
        {"claim": "baseline", "evidence": "experiment 1: validation accuracy 0.7734"},
        {"claim": "rounded", "evidence": "Experiment #1 reached 77.3%"},
        {"claim": "invented number", "evidence": "experiment 1: validation accuracy 0.8120"},
        {"claim": "invented run", "evidence": "experiment 4 overfitted"},
        {"claim": "count, not an id", "evidence": "remaining: experiments 5, best 0.7734"},
        {"claim": "bare id", "evidence": "#4 overfitted"},
    ], context(history))
    assert [f["verified"] for f in facts] == [True, True, False, False, True, False]
    assert "0.8120" in facts[2]["problem"] and "experiment 4" in facts[3]["problem"]
    from agent.planner import _numbers_in
    assert _numbers_in('{"gap_to_overall": -0.1512}') == {0.1512}  # "gap 0.1512" quotes it unsigned


def test_change_types_describe_what_each_experiment_changed():
    from agent.prompts import build_state

    configs = [ExperimentConfig("hist_gradient_boosting", {"l2_regularization": 1.0}),
               ExperimentConfig("hist_gradient_boosting", {"l2_regularization": 2.0}),
               ExperimentConfig("hist_gradient_boosting", {"l2_regularization": 2.0}, random_seed=7),
               ExperimentConfig("random_forest", {}),
               ExperimentConfig("hist_gradient_boosting", {"l2_regularization": 2.0},
                                feature_code="def transform(df):\n    return df"),
               ExperimentConfig("soft_voting_ensemble", {"members": [1, 4]})]
    history = [(c, ExperimentResult("success", {"accuracy": 0.7}, Path(f"m{i}.joblib"), 1.0, experiment_id=i))
               for i, c in enumerate(configs, 1)]
    types = [item["change_type"] for item in build_state(context(history))["experiment_history"]]
    assert types == ["baseline", "training", "seed", "model", "data", "ensemble"]


def test_exploration_focuses_are_reproducible_and_distinct():
    from agent.planner import exploration_focuses

    first = exploration_focuses(2, seed=0, step=3)
    assert first == exploration_focuses(2, seed=0, step=3)
    assert sorted(first[0]) != sorted(first[1])
    assert all(1 <= len(f) <= 3 and set(f) <= {"data", "model", "training"} for f in first)



def test_a_single_review_covers_every_category():
    from agent.planner import exploration_focuses
    from agent.prompts import build_review_prompt

    assert exploration_focuses(1, seed=0, step=3) == [["data", "model", "training"]]
    prompt = build_review_prompt(context([]), focus=["data", "model", "training"])
    assert "only reviewer" in prompt and "other reviewers" not in prompt


def test_prompts_warn_against_outdated_model_families():
    from agent.prompts import REVIEW_SYSTEM_PROMPT, SYSTEM_PROMPT

    for prompt in (SYSTEM_PROMPT, REVIEW_SYSTEM_PROMPT):
        assert "Outdated model families" in prompt and "linear classifiers" in prompt
