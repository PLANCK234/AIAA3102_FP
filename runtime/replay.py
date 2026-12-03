"""Offline single-step replay of planner decisions (prompt evaluation without full runs).

A formal run logs everything the planner saw before each decision: the task, the data
profile, every experiment result, the research notes, the reviews of that step and the
feature-code checks. `load_decision_states` rebuilds each decision state from events.jsonl;
`replay` asks the planner with the CURRENT prompts for that one decision only and compares
it with the recorded one. No model is trained, so a replay costs one LLM call per state.

What is compared (agent.prompts.decision_flags): seed or identical re-runs, a fourth
experiment in the same exploration category without a gain, and raising max_length past the
point where every input fits. The outcome of the original next experiment is shown as well.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, fields
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from agent.prompts import change_type, decision_flags
from runtime.budget import BudgetManager
from runtime.logger import ExperimentLogger
from runtime.schemas import ExperimentConfig, ExperimentResult, PlanningContext, TaskSpec, to_jsonable
from tools.algorithm_catalog import catalog_for_task


@dataclass(frozen=True)
class DecisionState:
    run: str
    step: int  # 1-based: the decision that chose experiment `step`
    context: PlanningContext
    notes: list[dict]  # research notes of earlier steps, as the planner held them
    reviews: list[dict]  # the reviews written for this step in the recorded run
    code_reports: dict[str, dict]  # feature code -> the runner's recorded check
    recorded: dict  # the recorded decision (agent_decision event)
    recorded_result: dict | None  # what the recorded experiment then scored


def load_decision_states(run_dir: Path, max_experiments: int | None = None) -> list[DecisionState]:
    """Every LLM decision of one run, in order. max_experiments overrides the run's cap, so a
    state can be shown as it would look under the current settings (at least one experiment is
    always shown as remaining). Runs from before research reviews existed have no research_note
    events; their decision events mark the steps instead."""
    events = [json.loads(line) for line in (Path(run_dir) / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    started = next(e for e in events if e["event"] == "run_started")
    if started.get("planner") != "llm":
        return []
    settings = started["settings"]
    task = _task(started["task"])
    profiled = next(e for e in events if e["event"] == "data_profiled")
    profile, hardware = profiled["profile"], started["hardware"]
    catalog = catalog_for_task(task.modality, task.task_type, profile, hardware.get("gpu", False))
    cap = max_experiments or settings["max_experiments"]
    budget = Decimal(str(settings["budget_rmb"]))
    run_start = _time(started)
    llm = settings["llm"]
    prices = BudgetManager(Path(settings["price_file"]), budget) if Path(settings["price_file"]).exists() else None

    with_notes = any(e["event"] == "research_note" for e in events)
    states, history, notes = [], [], []
    spent, largest, reviews, code_reports = Decimal("0"), Decimal("0"), [], {}
    step_spent, step_largest, step_seconds = Decimal("0"), Decimal("0"), 0.0
    for event in events:
        kind = event["event"]
        if kind == "llm_call_started":
            largest = max(largest, Decimal(str(event["reserved_rmb"])))
        elif kind == "llm_call_usage":
            spent = Decimal(str(event["spent_rmb"]))
        elif kind == "research_review":
            reviews.append({k: event[k] for k in ("analysis", "bottleneck", "fact_check", "candidates") if k in event})
        elif kind == "feature_code_checked":
            code_reports[event["code"]] = event["report"]
        elif kind == "research_note":
            for review, note_review in zip(reviews, event.get("reviews", []), strict=False):
                review["focus"] = note_review.get("focus")
            note = {k: event[k] for k in ("before_experiment", "reviews", "decision") if k in event}
            states.append(_state(run_dir, task, profile, catalog, history, notes, reviews, code_reports,
                                 cap, settings, step_spent, step_largest, step_seconds, budget, prices, llm,
                                 hardware))
            notes.append(note)
            reviews = []
        elif kind == "agent_decision" and not with_notes:
            if event["decision"].get("stop_condition") not in ("max_experiments_reached", "time_limit_reached"):
                states.append(_with(_state(run_dir, task, profile, catalog, history, notes, [], code_reports, cap,
                                           settings, step_spent, step_largest, step_seconds, budget, prices,
                                           llm, hardware), recorded=event["decision"]))
        elif kind == "agent_decision" and states and states[-1].recorded == {}:
            states[-1] = _with(states[-1], recorded=event["decision"])
        elif kind == "experiment_result":
            config = _config(event["experiment"])
            result = _result(event["result"])
            history.append((config, result))
            for i, state in enumerate(states):
                if state.step == event["experiment_id"]:
                    states[i] = _with(state, recorded_result={"status": result.status,
                                                              "score": result.score(task.metric)})
            # The runner builds the next state right after this result, before any further LLM call.
            step_spent, step_largest = spent, largest
            step_seconds = (_time(event) - run_start).total_seconds()
    return [s for s in states if s.recorded]


def replay(states: list[DecisionState], planner, logger: ExperimentLogger) -> list[dict]:
    """Ask the planner again at each state; returns one comparison row per state."""
    rows = []
    for state in states:
        earlier = [c for c, _ in state.context.history]
        recorded = state.recorded
        original = _config(recorded["experiment"]) if recorded.get("experiment") else None
        try:
            decision = planner.replay_decision(state.context, state.notes, state.reviews, state.code_reports)
            new = decision.experiment
            error = None
        except Exception as failure:  # one failed state must not end the whole replay
            decision, new, error = None, None, f"{type(failure).__name__}: {failure}"[:300]
        row = {
            "run": state.run, "step": state.step,
            "recorded": _describe(original, recorded, earlier, state.context),
            "recorded_result": state.recorded_result,
            "replayed": None if decision is None else _describe(new, to_jsonable(decision), earlier, state.context),
            "error": error,
        }
        logger.log("replay_step", **row)
        rows.append(row)
    return rows


def flagged_only(states: list[DecisionState]) -> list[DecisionState]:
    """The states whose recorded decision made a known mistake."""
    out = []
    for state in states:
        experiment = state.recorded.get("experiment")
        if experiment and decision_flags(_config(experiment), state.context):
            out.append(state)
    return out


def run_replay(run_dirs: list[Path], settings, *, budget_rmb: Decimal, flagged: bool = False,
               steps: set[int] | None = None, max_experiments: int | None = None,
               transport=None) -> tuple[Path, list[dict]]:
    """Replay the selected decision states of several runs with the current prompts.
    Every call is billed and logged like a run (outputs/replays/<id>/events.jsonl)."""
    from datetime import timezone
    from uuid import uuid4

    from agent.llm_client import ChatCompletionClient
    from agent.planner import LLMPlanner

    states = []
    for run_dir in run_dirs:
        loaded = load_decision_states(Path(run_dir), max_experiments)  # None keeps each run's own cap
        loaded = flagged_only(loaded) if flagged else loaded
        states += [s for s in loaded if steps is None or s.step in steps]
    out = Path(settings.output_dir) / "replays" / (
        datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:6])
    out.mkdir(parents=True, exist_ok=False)
    logger = ExperimentLogger(out / "events.jsonl")
    budget = BudgetManager(settings.price_file, budget_rmb)
    logger.log("replay_started", runs=[Path(r).name for r in run_dirs], states=len(states), flagged_only=flagged,
               max_experiments=max_experiments, budget_rmb=budget_rmb, model=settings.llm.model)
    client = ChatCompletionClient(settings.llm.model, budget, logger, base_url=settings.llm.base_url,
                                  timeout_seconds=settings.llm.timeout_seconds, max_calls=4 * len(states) + 1,
                                  transport=transport)
    planner = LLMPlanner(client, max_output_tokens=settings.llm.max_output_tokens, log=logger.log, max_retries=1,
                         retry_wait_seconds=0 if transport else 30)
    rows = replay(states, planner, logger)
    summary = {"states": len(rows), "cost_rmb": str(budget.spent_rmb),
               "recorded_flagged": sum(bool((r["recorded"] or {}).get("flags")) for r in rows),
               "replayed_flagged": sum(bool((r["replayed"] or {}).get("flags")) for r in rows),
               "replay_failed": sum(r["replayed"] is None for r in rows), "rows": rows}
    (out / "replay.json").write_text(json.dumps(to_jsonable(summary), ensure_ascii=False, indent=2), encoding="utf-8")
    logger.log("replay_completed", **{k: v for k, v in summary.items() if k != "rows"})
    return out, rows


# --------------------------------------------------------------------------- #
def _describe(config: ExperimentConfig | None, decision: dict, earlier: list, context: PlanningContext) -> dict:
    if config is None:
        return {"action": decision.get("action"), "stop_condition": decision.get("stop_condition"),
                "reason": (decision.get("reason") or "")[:400]}
    return {"action": "experiment", "algorithm": config.algorithm, "parameters": config.parameters,
            "random_seed": config.random_seed, "search": bool(config.search),
            "feature_code": bool(config.feature_code),
            "change_type": change_type(config, earlier, context.algorithm_catalog),
            "flags": decision_flags(config, context),
            "reason": (decision.get("reason") or "")[:400]}


def _state(run_dir, task, profile, catalog, history, notes, reviews, code_reports, cap, settings, spent,
           largest, seconds, budget, prices, llm, hardware) -> DecisionState:
    remaining_budget = budget - spent
    headroom = None
    if prices is not None:
        typical = prices.cost(llm["model"], 20_000, llm["max_output_tokens"])
        soft = Decimal(str(settings.get("soft_budget_rmb", budget)))
        headroom = min(soft - spent, remaining_budget - 2 * max(largest, typical))
    context = PlanningContext(task=task, data_profile=profile, algorithm_catalog=catalog, history=tuple(history),
                              remaining_experiments=max(1, cap - len(history)),
                              remaining_seconds=settings["max_run_minutes"] * 60 - seconds,
                              remaining_budget_rmb=remaining_budget, hardware=hardware,
                              budget_before_wrap_up_rmb=headroom)
    return DecisionState(Path(run_dir).name, len(history) + 1, context, list(notes),
                         [dict(r) for r in reviews], dict(code_reports), {}, None)


def _with(state: DecisionState, **changes) -> DecisionState:
    return DecisionState(**{**{f.name: getattr(state, f.name) for f in fields(state)}, **changes})


def _task(raw: dict) -> TaskSpec:
    known = {f.name for f in fields(TaskSpec)}
    values = {k: v for k, v in raw.items() if k in known}
    for key in ("train_path", "validation_path", "test_path", "train_labels_path", "validation_labels_path",
                "test_labels_path"):
        if values.get(key):
            values[key] = Path(values[key])
    if values.get("input_columns") is not None:
        values["input_columns"] = tuple(values["input_columns"])
    if values.get("feature_names") is not None:
        values["feature_names"] = tuple(values["feature_names"])
    return TaskSpec(**values)


def _config(raw: dict) -> ExperimentConfig:
    known = {f.name for f in fields(ExperimentConfig)}
    return ExperimentConfig(**{k: v for k, v in raw.items() if k in known})


def _result(raw: dict) -> ExperimentResult:
    known = {f.name for f in fields(ExperimentResult)}
    values = {k: v for k, v in raw.items() if k in known}
    values["model_path"] = Path(values["model_path"]) if values.get("model_path") else None
    return ExperimentResult(**values)


def _time(event: dict) -> datetime:
    return datetime.fromisoformat(event["time_utc"])
