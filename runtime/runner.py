"""The one place where the agent and the ML tools meet.

    load train/validation -> profile data -> loop { agent decides -> tool trains
    and validates -> result fed back } -> select best by validation score ->
    refit on train+validation (optional) -> evaluate once on test -> write report

Everything is written to outputs/<run id>/:
    events.jsonl            append-only audit log (decisions, experiments, LLM usage)
    experiments/NN-*/       one folder per experiment (model + validation probabilities)
    final_model.joblib      the delivered classifier (preprocessing included)
    test_predictions.csv    predictions for the test split, in input row order
    summary.json, report.md the run summary for humans and for the course report
"""

from __future__ import annotations

import json
import os
import shutil
import traceback
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from typing import Callable
from uuid import uuid4

from agent.controller import AgentController
from agent.planner import LLMPlanner, RuleBasedPlanner
from runtime.budget import BudgetManager
from runtime.config import RunSettings
from runtime.logger import ExperimentLogger
from runtime.report import write_run_report
from runtime.schemas import ENSEMBLE_ALGORITHM, ExperimentConfig, ExperimentResult, PlanningContext, TaskSpec
from tools.algorithm_catalog import catalog_for_task
from tools.data_loading import load_development_data, load_test_split
from tools.data_profiler import profile_data
from tools.feature_engineering import check_feature_code
from tools.training import (
    compare_with_best,
    load_classifier,
    predict_split,
    refit_on_development_data,
    run_ensemble,
    run_experiment,
    save_classifier,
)

PlannerFactory = Callable[[BudgetManager | None, ExperimentLogger], object]


@dataclass
class RunOutcome:
    run_dir: Path
    selected: ExperimentResult
    final_model_path: Path
    test_metrics: dict[str, float] | None
    summary: dict


def detect_hardware() -> dict:
    info = {"cpu_cores": os.cpu_count(), "gpu": False}
    try:
        import torch

        if torch.cuda.is_available():
            properties = torch.cuda.get_device_properties(0)
            info.update(gpu=True, gpu_name=properties.name, gpu_memory_gb=round(properties.total_memory / 1024**3, 1))
    except Exception:  # torch missing or broken: CPU only
        pass
    return info


def default_planner_factory(settings: RunSettings, transport=None) -> PlannerFactory:
    def factory(budget: BudgetManager | None, logger: ExperimentLogger):
        if settings.planner == "rules":
            return RuleBasedPlanner()
        from agent.llm_client import ChatCompletionClient

        client = ChatCompletionClient(settings.llm.model, budget, logger, base_url=settings.llm.base_url,
                                      timeout_seconds=settings.llm.timeout_seconds,
                                      max_calls=settings.llm.max_calls, transport=transport)
        return LLMPlanner(client, max_output_tokens=settings.llm.max_output_tokens, log=logger.log,
                          review_samples=settings.llm.review_samples, retry_wait_seconds=30)
    return factory


def run_task(task: TaskSpec, settings: RunSettings, *, task_label: str = "task",
             planner_factory: PlannerFactory | None = None) -> RunOutcome:
    started = perf_counter()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S") + f"-{task_label}-{uuid4().hex[:6]}"
    run_dir = Path(settings.output_dir) / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    logger = ExperimentLogger(run_dir / "events.jsonl", echo=True)
    budget = BudgetManager(settings.price_file, settings.budget_rmb) if settings.planner == "llm" else None
    evaluate_test = settings.mode == "formal" or settings.evaluate_test
    hardware = detect_hardware()
    logger.log("run_started", run_id=run_id, mode=settings.mode, planner=settings.planner, task=task,
               settings=settings, hardware=hardware,
               price=None if budget is None else budget.price_for(settings.llm.model))
    try:
        planner = (planner_factory or default_planner_factory(settings))(budget, logger)
        controller = AgentController(planner, task.metric, log=logger.log)

        data = load_development_data(task)
        profile = profile_data(data, task.modality)
        catalog = catalog_for_task(task.modality, task.task_type, profile, hardware["gpu"])
        logger.log("data_profiled", profile=profile, input_columns=data.input_columns,
                   available_algorithms=sorted(catalog))
        if hasattr(planner, "code_checker"):  # lets the planner test feature code before spending an experiment
            planner.code_checker = lambda code: _checked_feature_code(code, data, task.modality, logger)

        decisions = _experiment_loop(task, settings, controller, data, profile, catalog, hardware,
                                     budget, logger, run_dir, started)
        choice = controller.select_final(len(data.validation))
        if choice is None:
            raise RuntimeError("No experiment succeeded; there is no model to deliver")
        selected_config, selected, selection_rule = choice
        logger.log("model_selected", experiment_id=selected.experiment_id, algorithm=selected_config.algorithm,
                   validation_metrics=selected.validation_metrics, rule=selection_rule)

        final_model_path = _build_final_model(task, settings, controller, data, selected_config, selected,
                                              run_dir, logger)
        test_metrics = _evaluate_on_test(task, final_model_path, run_dir, logger) if evaluate_test else None
    except Exception as error:
        logger.log("run_failed", error_type=type(error).__name__, error=str(error))
        raise

    summary = _summary(task, settings, run_id, controller, decisions, selected_config, selected,
                       final_model_path, test_metrics, budget, planner, perf_counter() - started, hardware)
    summary["selected"]["rule"] = selection_rule
    (run_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    write_run_report(summary, run_dir / "report.md")
    logger.log("run_completed", final_model=final_model_path, test_metrics=test_metrics,
               llm_cost_rmb=summary["llm_usage"]["cost_rmb"])
    return RunOutcome(run_dir, selected, final_model_path, test_metrics, summary)


def _experiment_loop(task, settings, controller, data, profile, catalog, hardware, budget, logger,
                     run_dir, started) -> list[dict]:
    decisions = []
    while True:
        context = PlanningContext(
            task=task, data_profile=profile, algorithm_catalog=catalog, history=tuple(controller.history),
            remaining_experiments=settings.max_experiments - len(controller.history),
            remaining_seconds=settings.max_run_minutes * 60 - (perf_counter() - started),
            remaining_budget_rmb=None if budget is None else budget.remaining_rmb, hardware=hardware,
            budget_before_wrap_up_rmb=None if budget is None else budget.wrap_up_headroom_rmb(
                settings.soft_budget_rmb, settings.llm.model, settings.llm.max_output_tokens))
        decision = controller.next_decision(context)
        logger.log("agent_decision", decision=decision)
        decisions.append({"action": decision.action, "reason": decision.reason,
                          "stop_condition": decision.stop_condition})
        if decision.action == "stop":
            return decisions

        experiment_id = len(controller.history) + 1
        config = decision.experiment
        result = _run_one_experiment(task, config, data, controller, run_dir, experiment_id)
        best = controller.best_result
        if best is not None and result.score(task.metric) is not None:
            try:
                comparison = compare_with_best(result, best, data, task.metric)
                result = replace(result, diagnostics={**(result.diagnostics or {}), "versus_best": comparison})
            except Exception as error:
                logger.log("comparison_failed", experiment_id=experiment_id, error=str(error)[:300])
        controller.record(config, result)
        decisions[-1]["experiment_id"] = experiment_id
        logger.log("experiment_result", experiment_id=experiment_id, experiment=config, result=result)


def _checked_feature_code(code: str, data, modality: str, logger) -> dict:
    report = check_feature_code(code, data, modality)
    logger.log("feature_code_checked", ok=report["ok"], report=report, code=code)
    return report


def _run_one_experiment(task, config: ExperimentConfig, data, controller, run_dir: Path,
                        experiment_id: int) -> ExperimentResult:
    artifact_dir = run_dir / "experiments" / f"{experiment_id:02d}-{config.algorithm}"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    try:
        if config.algorithm == ENSEMBLE_ALGORITHM:
            earlier = {r.experiment_id: r for _, r in controller.history}
            return run_ensemble(task, config, data, earlier, artifact_dir, experiment_id)
        return run_experiment(task, config, data, artifact_dir, experiment_id)
    except Exception as error:  # a failed experiment is feedback, not the end of the run
        detail = traceback.format_exception_only(type(error), error)[-1].strip()
        return ExperimentResult("failed", {}, None, perf_counter() - started, detail[:1000], experiment_id)


def _build_final_model(task, settings, controller, data, config, selected, run_dir, logger) -> Path:
    final_path = run_dir / "final_model.joblib"
    if settings.final_refit:
        try:
            history = {r.experiment_id: (c, r) for c, r in controller.history}
            refit = refit_on_development_data(task, config, selected, data, history)
            save_classifier(refit, final_path)
            logger.log("final_model_refit", experiment_id=selected.experiment_id,
                       rows=len(data.train) + len(data.validation),
                       training_summary=refit.training_summary)
            return final_path
        except Exception as error:
            logger.log("final_refit_failed", error=str(error)[:500], fallback="selected validated model")
    shutil.copyfile(selected.model_path, final_path)
    logger.log("final_model_copied", experiment_id=selected.experiment_id)
    return final_path


def _evaluate_on_test(task, final_model_path: Path, run_dir: Path, logger) -> dict | None:
    """The only place where the test split is read, after the model is fixed."""
    if task.test_path is None:
        logger.log("test_evaluation_skipped", reason="task has no test_path")
        return None
    classifier = load_classifier(final_model_path)
    predictions, metrics = predict_split(classifier, load_test_split(task))
    predictions.to_csv(run_dir / "test_predictions.csv", index=False)
    logger.log("test_evaluation", rows=len(predictions), metrics=metrics,
               predictions_file="test_predictions.csv")
    return metrics


def _summary(task, settings, run_id, controller, decisions, selected_config, selected, final_model_path,
             test_metrics, budget, planner, elapsed, hardware) -> dict:
    experiments = []
    reasons = {d.get("experiment_id"): d["reason"] for d in decisions if d.get("experiment_id")}
    for config, result in controller.history:
        experiments.append({"id": result.experiment_id, "algorithm": config.algorithm, "parameters": config.parameters,
                            "feature_code": config.feature_code, "search": config.search,
                            "random_seed": config.random_seed,
                            "status": result.status, "validation_metrics": result.validation_metrics,
                            "runtime_seconds": round(result.runtime_seconds, 1), "notes": result.notes,
                            "error": result.error, "reason": reasons.get(result.experiment_id),
                            "diagnostics": result.diagnostics})
    client = getattr(planner, "client", None)
    usage = {"calls": 0, "input_tokens": 0, "output_tokens": 0, "cost_rmb": "0", "unresolved_calls": 0}
    if budget is not None:
        price = budget.price_for(settings.llm.model)
        usage = {"model": settings.llm.model, "calls": len(budget.records),
                 "input_tokens": sum(r.input_tokens for r in budget.records),
                 "output_tokens": sum(r.output_tokens for r in budget.records),
                 "cost_rmb": str(budget.spent_rmb), "budget_rmb": str(budget.limit_rmb),
                 "unresolved_calls": getattr(client, "unresolved_calls", 0),
                 "calls_booked_at_upper_bound": getattr(client, "calls_booked_at_upper_bound", 0),
                 "price_rmb_per_million_tokens": {"input": str(price.input_rmb_per_million),
                                                  "output": str(price.output_rmb_per_million)},
                 "listed_price_per_million_tokens": {"currency": price.currency,
                                                     "input": str(price.listed_input_per_million),
                                                     "output": str(price.listed_output_per_million)},
                 "price_verified": price.verified, "price_source": price.source}
    return {
        "run_id": run_id, "mode": settings.mode, "planner": settings.planner, "elapsed_minutes": round(elapsed / 60, 1),
        "task": {"modality": task.modality, "task_type": task.task_type, "metric": task.metric},
        "hardware": hardware, "experiments": experiments, "stop": decisions[-1] if decisions else None,
        "selected": {"experiment_id": selected.experiment_id, "algorithm": selected_config.algorithm,
                     "parameters": selected_config.parameters, "validation_metrics": selected.validation_metrics,
                     "searched_parameters": ((selected.diagnostics or {}).get("search") or {}).get("best_parameters")},
        "final_model": str(final_model_path), "final_refit": settings.final_refit,
        "test_metrics": test_metrics, "llm_usage": usage,
        "research_notes": list(getattr(planner, "notes", [])),
    }
