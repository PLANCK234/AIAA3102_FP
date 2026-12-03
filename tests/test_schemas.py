from decimal import Decimal
from pathlib import Path

import pytest

from runtime.schemas import (
    AgentDecision,
    ExperimentConfig,
    ExperimentResult,
    TaskSpec,
    UsageRecord,
    to_jsonable,
    validate_parameters,
)


def test_task_spec_requires_explicit_validation_and_labels():
    with pytest.raises(ValueError, match="validation"):
        TaskSpec("tabular", "binary", "accuracy", "label", Path("train.csv"))
    with pytest.raises(ValueError, match="labels file"):
        TaskSpec("tabular", "binary", "accuracy", "label", Path("X.npy"), validation_fraction=0.2)
    with pytest.raises(ValueError, match="metric"):
        TaskSpec("tabular", "binary", "auc", "label", Path("train.csv"), validation_fraction=0.2)


def test_test_file_cannot_be_used_for_development():
    with pytest.raises(ValueError, match="Test files"):
        TaskSpec("tabular", "binary", "accuracy", "label", Path("same.csv"), validation_fraction=0.2,
                 test_path=Path("same.csv"))


def test_validate_parameters_fills_defaults_and_rejects_bad_values():
    specs = {"C": {"type": "float", "min": 0.1, "max": 10, "default": 1.0},
             "kind": {"type": "choice", "choices": ["a", "b"], "default": "a"},
             "members": {"type": "experiment_ids", "min_items": 2, "max_items": 3}}
    assert validate_parameters(specs, {"C": 2, "members": [1, 2]}) == {"C": 2.0, "kind": "a", "members": [1, 2]}
    for bad in ({"C": 0}, {"C": float("nan")}, {"C": True}, {"kind": "c"}, {"members": [1]},
                {"members": [1, 1]}, {"extra": 1}):
        with pytest.raises(ValueError):
            validate_parameters(specs, {"members": [1, 2], **bad})


def test_result_score_only_for_successful_finite_results():
    good = ExperimentResult("success", {"accuracy": 0.9}, Path("m.joblib"), 1.0)
    assert good.score("accuracy") == 0.9
    assert good.score("f1_macro") is None
    assert ExperimentResult("success", {"accuracy": float("nan")}, Path("m"), 1).score("accuracy") is None
    assert ExperimentResult("failed", {"accuracy": 0.9}, None, 1).score("accuracy") is None


def test_decisions_and_usage_records_are_checked():
    with pytest.raises(ValueError):
        AgentDecision("experiment", "no config")
    with pytest.raises(ValueError):
        AgentDecision("stop", "no condition")
    with pytest.raises(ValueError):
        UsageRecord("Qwen-x", 1, 1, Decimal("1"), Decimal("1"), Decimal("0"))
    decision = AgentDecision("experiment", "try", ExperimentConfig("logistic_regression", {"C": 1.0}))
    assert to_jsonable(decision)["experiment"]["parameters"] == {"C": 1.0}


def test_console_echo_never_stops_a_run(tmp_path, monkeypatch):
    import io
    import sys

    from runtime.logger import ExperimentLogger

    console = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")  # a console code page without "→"
    monkeypatch.setattr(sys, "stdout", console)
    logger = ExperimentLogger(tmp_path / "events.jsonl", echo=True)
    logger.log("agent_decision", reason="baseline → tuned")
    assert logger.read()[0]["reason"] == "baseline → tuned"  # the audit log keeps the exact text
