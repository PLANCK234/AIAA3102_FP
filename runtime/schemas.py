"""Shared data contracts.

Every package (agent, tools, models, runtime) may import this module, but the
agent package never imports tools/models and vice versa. runtime/runner.py is
the only place where the two sides meet.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal

Modality = Literal["tabular", "text", "image"]
TaskType = Literal["binary", "multiclass"]
Action = Literal["experiment", "stop"]

MODALITIES = ("tabular", "text", "image")
TASK_TYPES = ("binary", "multiclass")
METRICS = ("accuracy", "f1_macro", "balanced_accuracy")

# The pseudo-algorithm that averages the probabilities of earlier experiments.
ENSEMBLE_ALGORITHM = "soft_voting_ensemble"


# --------------------------------------------------------------------------- #
# Task description
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class TaskSpec:
    """Everything the agent is told about a classification task.

    Paths may point to CSV/TSV files, paired feature/label NPY arrays, or
    image folders laid out as ``root/<class name>/<image file>``.
    The test split is only read by the final evaluation step of the runner.
    """

    modality: Modality
    task_type: TaskType
    metric: str
    target_column: str
    train_path: Path
    validation_path: Path | None = None
    test_path: Path | None = None
    train_labels_path: Path | None = None
    validation_labels_path: Path | None = None
    test_labels_path: Path | None = None
    feature_names: tuple[str, ...] | None = None  # column names for NPY features
    input_columns: tuple[str, ...] | None = None  # restrict the inputs; default = all non-target columns
    validation_fraction: float | None = None  # used only when no validation file exists
    validation_seed: int = 42

    def __post_init__(self) -> None:
        if self.modality not in MODALITIES:
            raise ValueError(f"modality must be one of {MODALITIES}")
        if self.task_type not in TASK_TYPES:
            raise ValueError(f"task_type must be one of {TASK_TYPES}")
        if self.metric not in METRICS:
            raise ValueError(f"metric must be one of {METRICS}")
        if not self.target_column:
            raise ValueError("target_column must be given explicitly")
        if self.validation_path is None and self.validation_fraction is None:
            raise ValueError("Give either validation_path or validation_fraction")
        if self.validation_fraction is not None and not 0 < self.validation_fraction < 1:
            raise ValueError("validation_fraction must be between 0 and 1")
        for features, labels, split in (
            (self.train_path, self.train_labels_path, "train"),
            (self.validation_path, self.validation_labels_path, "validation"),
            (self.test_path, self.test_labels_path, "test"),
        ):
            # Test labels are optional: an unlabeled test set only yields predictions.
            if features is not None and features.suffix.lower() == ".npy" and labels is None and split != "test":
                raise ValueError(f"NPY {split} features need a matching labels file")
        if set(self.development_paths()) & set(self.held_out_paths()):
            raise ValueError("Test files must not also be train or validation files")

    def development_paths(self) -> list[Path]:
        paths = (self.train_path, self.train_labels_path, self.validation_path, self.validation_labels_path)
        return [p.resolve() for p in paths if p is not None]

    def held_out_paths(self) -> list[Path]:
        return [p.resolve() for p in (self.test_path, self.test_labels_path) if p is not None]


# --------------------------------------------------------------------------- #
# Experiments
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ExperimentConfig:
    """One candidate solution: an algorithm from the catalog, its parameters and,
    optionally, feature-engineering code (see runtime/feature_code.py)."""

    algorithm: str
    parameters: dict[str, Any] = field(default_factory=dict)
    random_seed: int = 42
    max_seconds: int = 900  # soft limit: iterative trainers stop early, the runtime is always recorded
    feature_code: str | None = None  # Python source defining transform(df); applied to every split
    search: dict[str, Any] | None = None  # Optuna search on train-split cross-validation, see validate_search

    def __post_init__(self) -> None:
        if not self.algorithm:
            raise ValueError("algorithm is required")
        if self.max_seconds <= 0:
            raise ValueError("max_seconds must be positive")


@dataclass(frozen=True)
class ExperimentResult:
    status: Literal["success", "failed"]
    validation_metrics: dict[str, float]
    model_path: Path | None
    runtime_seconds: float
    error: str | None = None
    experiment_id: int = 0
    notes: str | None = None  # e.g. "stopped early at the time limit"
    diagnostics: dict[str, Any] | None = None  # error analysis shown to the planner (no test data)

    def score(self, metric: str) -> float | None:
        """The validation score if this result can be selected, otherwise None."""
        value = self.validation_metrics.get(metric)
        if self.status != "success" or self.model_path is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            return None
        return float(value)


@dataclass(frozen=True)
class AgentDecision:
    action: Action
    reason: str
    experiment: ExperimentConfig | None = None
    stop_condition: str | None = None

    def __post_init__(self) -> None:
        if self.action not in ("experiment", "stop"):
            raise ValueError("action must be experiment or stop")
        if self.action == "experiment" and self.experiment is None:
            raise ValueError("An experiment decision needs an experiment config")
        if self.action == "stop" and not self.stop_condition:
            raise ValueError("A stop decision needs a stop_condition")


@dataclass(frozen=True)
class PlanningContext:
    """What the planner sees before each decision. Never contains test data."""

    task: TaskSpec
    data_profile: dict[str, Any]
    algorithm_catalog: dict[str, Any]
    history: tuple[tuple[ExperimentConfig, ExperimentResult], ...]
    remaining_experiments: int
    remaining_seconds: float
    remaining_budget_rmb: Decimal | None
    hardware: dict[str, Any]
    budget_before_wrap_up_rmb: Decimal | None = None  # soft limit minus spend; <= 0 means wrap up


# --------------------------------------------------------------------------- #
# LLM accounting
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class UsageRecord:
    model: str
    input_tokens: int
    output_tokens: int
    input_price_per_million_rmb: Decimal
    output_price_per_million_rmb: Decimal
    cost_rmb: Decimal

    def __post_init__(self) -> None:
        if not self.model or min(self.input_tokens, self.output_tokens) < 0:
            raise ValueError("Model and nonnegative token counts are required")
        if min(self.input_price_per_million_rmb, self.output_price_per_million_rmb) < 0:
            raise ValueError("Prices must be nonnegative")
        expected = (
            self.input_price_per_million_rmb * self.input_tokens
            + self.output_price_per_million_rmb * self.output_tokens
        ) / Decimal(1_000_000)
        if self.cost_rmb != expected:
            raise ValueError("Usage cost does not match the token prices")


# --------------------------------------------------------------------------- #
# Parameter validation shared by the agent (to reject bad LLM output) and the
# tools (to protect the trainers). Catalog entries are plain JSON-like dicts:
#   {"type": "float", "min": 0.001, "max": 100, "default": 1.0}
#   {"type": "int", "min": 1, "max": 10, "default": 3}
#   {"type": "choice", "choices": ["a", "b"], "default": "a"}
#   {"type": "bool", "default": false}
#   {"type": "experiment_ids", "min_items": 2, "max_items": 5}
# --------------------------------------------------------------------------- #
def validate_parameters(parameter_specs: dict[str, dict], parameters: dict[str, Any]) -> dict[str, Any]:
    """Return parameters with defaults filled in, or raise ValueError."""
    if not isinstance(parameters, dict):
        raise ValueError("parameters must be an object")
    unknown = set(parameters) - set(parameter_specs)
    if unknown:
        raise ValueError(f"Unknown parameters {sorted(unknown)}; allowed: {sorted(parameter_specs)}")
    cleaned: dict[str, Any] = {}
    for name, spec in parameter_specs.items():
        if name not in parameters:
            if "default" not in spec:
                raise ValueError(f"Parameter {name!r} is required")
            cleaned[name] = spec["default"]
            continue
        cleaned[name] = _check_value(name, spec, parameters[name])
    return cleaned


def _check_value(name: str, spec: dict, value: Any) -> Any:
    kind = spec["type"]
    if kind == "bool":
        if not isinstance(value, bool):
            raise ValueError(f"{name} must be true or false")
        return value
    if kind == "choice":
        if value not in spec["choices"]:
            raise ValueError(f"{name} must be one of {spec['choices']}")
        return value
    if kind == "experiment_ids":
        if not isinstance(value, list) or not all(type(v) is int for v in value):
            raise ValueError(f"{name} must be a list of experiment ids")
        if len(set(value)) != len(value):
            raise ValueError(f"{name} must not repeat ids")
        if not spec.get("min_items", 1) <= len(value) <= spec.get("max_items", 10):
            raise ValueError(f"{name} needs {spec.get('min_items', 1)}-{spec.get('max_items', 10)} ids")
        return list(value)
    if kind == "int":
        if type(value) is not int:
            raise ValueError(f"{name} must be an integer")
    elif kind == "float":
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")
        value = float(value)
    else:
        raise ValueError(f"Unknown parameter type {kind!r}")
    if not spec["min"] <= value <= spec["max"]:
        raise ValueError(f"{name} must be within [{spec['min']}, {spec['max']}]")
    return value


# --------------------------------------------------------------------------- #
# Hyperparameter search inside one experiment (Optuna, cross-validation on the
# train split only; the validation split is not touched while searching):
#   {"parameters": {"learning_rate": {"low": 0.01, "high": 0.2, "log": true},
#                   "max_leaf_nodes": {"low": 8, "high": 64},
#                   "class_weight": {"choices": ["none", "balanced"]}},
#    "trials": 30, "folds": 3, "max_minutes": 10}
# Parameters not searched keep the experiment's fixed value (or default); the
# fixed values are also evaluated as the first trial.
# --------------------------------------------------------------------------- #
SEARCH_LIMITS = {"trials": (4, 100, 30), "folds": (2, 5, 3), "max_minutes": (1, 30, 10)}


def validate_search(parameter_specs: dict[str, dict], search: Any) -> dict[str, Any]:
    """Return a normalised search description, or raise ValueError."""
    if not isinstance(search, dict):
        raise ValueError("search must be an object")
    unknown = set(search) - {"parameters", *SEARCH_LIMITS}
    if unknown:
        raise ValueError(f"Unexpected search fields {sorted(unknown)}")
    space = search.get("parameters")
    if not isinstance(space, dict) or not space:
        raise ValueError("search.parameters must name at least one parameter")
    cleaned: dict[str, Any] = {"parameters": {}}
    for name, item in space.items():
        if name not in parameter_specs:
            raise ValueError(f"search: unknown parameter {name!r}; allowed: {sorted(parameter_specs)}")
        cleaned["parameters"][name] = _check_search_item(name, parameter_specs[name], item)
    for key, (low, high, default) in SEARCH_LIMITS.items():
        value = search.get(key, default)
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f"search.{key} must be an integer within [{low}, {high}]")
        cleaned[key] = value
    return cleaned


def _check_search_item(name: str, spec: dict, item: Any) -> dict[str, Any]:
    if not isinstance(item, dict):
        raise ValueError(f"search.{name} must be an object")
    kind = spec["type"]
    if kind in ("choice", "bool"):
        if set(item) != {"choices"} or not isinstance(item["choices"], list) or len(item["choices"]) < 2:
            raise ValueError(f"search.{name} needs {{\"choices\": [at least two values]}}")
        values = [_check_value(name, spec, v) for v in item["choices"]]
        if len(set(map(repr, values))) != len(values):
            raise ValueError(f"search.{name} repeats a choice")
        return {"choices": values}
    if kind not in ("int", "float"):
        raise ValueError(f"{name} cannot be searched")
    if not set(item) <= {"low", "high", "log"} or "low" not in item or "high" not in item:
        raise ValueError(f"search.{name} needs low and high (and optionally log)")
    low, high = _check_value(name, spec, item["low"]), _check_value(name, spec, item["high"])
    log = item.get("log", False)
    if not isinstance(log, bool):
        raise ValueError(f"search.{name}.log must be true or false")
    if not low < high:
        raise ValueError(f"search.{name}: low must be below high")
    if log and low <= 0:
        raise ValueError(f"search.{name}: a log range needs low > 0")
    return {"low": low, "high": high, "log": log}


def standard_error(score: float, rows: int) -> float:
    """Binomial standard error of a proportion-like validation score on `rows` rows: the size
    of difference between two experiments that is indistinguishable from noise."""
    if rows <= 0:
        return float("nan")
    score = min(max(float(score), 0.0), 1.0)
    return math.sqrt(max(score * (1 - score), 0.25 / rows) / rows)


def to_jsonable(value: Any) -> Any:
    """Convert dataclasses, paths, decimals and numpy scalars for JSON logs."""
    if hasattr(value, "__dataclass_fields__"):
        return to_jsonable(asdict(value))
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [to_jsonable(v) for v in value]
    if isinstance(value, (Path, Decimal)):
        return str(value)
    if isinstance(value, date):
        return value.isoformat()
    if hasattr(value, "item") and callable(value.item):  # numpy scalar
        return value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value
