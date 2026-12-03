"""Wrap-up headroom, one-standard-error selection, noise information and deep-model early exits."""

import json
from decimal import Decimal
from pathlib import Path

import pytest
import torch

from agent.controller import AgentController
from agent.planner import RuleBasedPlanner
from agent.prompts import build_state
from models.torch_helpers import EpochTracker
from runtime.budget import BudgetManager
from runtime.schemas import ExperimentConfig, ExperimentResult, PlanningContext, TaskSpec, standard_error


def _result(i, score):
    return ExperimentResult("success", {"accuracy": score}, Path(f"m{i}.joblib"), 1.0, experiment_id=i)


def _controller(*items):
    controller = AgentController(RuleBasedPlanner(), "accuracy")
    for i, (algorithm, score) in enumerate(items, 1):
        parameters = {"members": [1, 2]} if algorithm == "soft_voting_ensemble" else {}
        controller.record(ExperimentConfig(algorithm, parameters), _result(i, score))
    return controller


def test_wrap_up_starts_before_the_hard_limit_cannot_pay_for_the_wrap_up_call(price_file):
    budget = BudgetManager(price_file, Decimal("20"))
    # fixture prices: 1 RMB / 2 RMB per million tokens -> one 1M-input-token call reserves 1 RMB
    budget.ensure_capacity("Qwen-fixture", 1_000_000, 0)
    budget.record("Qwen-fixture", 17_000_000, 0)  # spent 17, remaining 3
    headroom = budget.wrap_up_headroom_rmb(Decimal("18"), "Qwen-fixture", 0)
    assert headroom == Decimal("1")  # min(18 - 17, 3 - 2 x 1)
    budget.ensure_capacity("Qwen-fixture", 2_000_000, 0)  # a larger prompt raises the reserve
    assert budget.wrap_up_headroom_rmb(Decimal("18"), "Qwen-fixture", 0) == Decimal("-1")


def test_single_model_within_one_standard_error_beats_an_ensemble():
    rows = 940
    margin = standard_error(0.787, rows)
    assert 0.012 < margin < 0.015
    controller = _controller(("logistic_regression", 0.777), ("logistic_regression", 0.70),
                             ("soft_voting_ensemble", 0.787))
    config, result, rule = controller.select_final(rows)
    assert result.experiment_id == 1 and "simpler single model" in rule


def test_ensemble_is_kept_when_it_is_clearly_better_and_single_best_is_never_replaced():
    controller = _controller(("logistic_regression", 0.70), ("logistic_regression", 0.71),
                             ("soft_voting_ensemble", 0.80))
    assert controller.select_final(940)[1].experiment_id == 3
    controller = _controller(("logistic_regression", 0.78), ("random_forest", 0.775))
    assert controller.select_final(940)[1].experiment_id == 1


def test_planner_state_reports_the_validation_noise():
    task = TaskSpec("tabular", "binary", "accuracy", "label", Path("a.csv"), Path("b.csv"))
    context = PlanningContext(task, {"validation_rows": 2030}, {}, ((ExperimentConfig("x"), _result(1, 0.76)),),
                              5, 600.0, None, {})
    noise = build_state(context)["noise"]
    assert noise["validation_rows"] == 2030 and noise["validation_standard_error"] == pytest.approx(0.0095, abs=1e-3)
    json.dumps(noise)


def test_epoch_tracker_stops_collapsed_and_stalled_training():
    model = torch.nn.Linear(2, 2)
    collapsed = EpochTracker(None, patience=3, chance_score=0.50)
    for epoch, score in enumerate([0.51, 0.50, 0.505], 1):
        collapsed.end_epoch(epoch, model, score)
    assert collapsed.finished and collapsed.summary()["collapsed"]

    late_start = EpochTracker(None, patience=3, chance_score=0.50)  # recovers in epoch 3: keep going
    for epoch, score in enumerate([0.55, 0.50, 0.74], 1):
        late_start.end_epoch(epoch, model, score)
    assert not late_start.finished

    stalled = EpochTracker(None, patience=3, chance_score=0.50)
    for epoch, score in enumerate([0.70, 0.76, 0.75, 0.75, 0.74], 1):
        stalled.end_epoch(epoch, model, score)
    assert stalled.finished and stalled.best_epoch == 2 and stalled.summary()["stopped_without_improvement"]
