"""Load task files and run settings from YAML. Relative paths resolve against
the folder of the YAML file, so configs work from any working directory."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, replace
from decimal import Decimal
from pathlib import Path

import yaml

from runtime.schemas import TaskSpec

TASK_PATH_KEYS = ("train_path", "validation_path", "test_path",
                  "train_labels_path", "validation_labels_path", "test_labels_path")


@dataclass(frozen=True)
class LLMSettings:
    model: str = "DeepSeek-V4-Pro"
    base_url: str = "https://aigc-api.hkust-gz.edu.cn/api/v2"
    max_output_tokens: int = 32768
    max_calls: int = 200
    timeout_seconds: int = 1800
    review_samples: int = 2  # independent research reviews before each decision (0 = decide directly)


@dataclass(frozen=True)
class RunSettings:
    mode: str = "development"  # development | formal
    planner: str = "rules"  # rules | llm
    max_experiments: int = 5
    max_run_minutes: float = 240
    budget_rmb: Decimal = Decimal("20")
    soft_budget_rmb: Decimal = Decimal("18")
    final_refit: bool = True
    evaluate_test: bool = False  # always True in formal mode
    output_dir: Path = Path("outputs")
    price_file: Path = Path("configs/model_prices.yaml")
    llm: LLMSettings = field(default_factory=LLMSettings)

    def __post_init__(self) -> None:
        if self.mode not in ("development", "formal"):
            raise ValueError("mode must be development or formal")
        if self.planner not in ("rules", "llm"):
            raise ValueError("planner must be rules or llm")
        if self.max_experiments < 1 or self.max_run_minutes <= 0:
            raise ValueError("max_experiments and max_run_minutes must be positive")
        if not Decimal("0") < self.soft_budget_rmb <= self.budget_rmb:
            raise ValueError("soft_budget_rmb must be positive and not above budget_rmb")
        if self.mode == "formal" and self.planner != "llm":
            raise ValueError("Formal runs must use the LLM planner")


def _yaml_mapping(path: Path) -> dict:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return data


def _resolve(base: Path, value) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (base / path).resolve()


def load_task(path: Path) -> TaskSpec:
    data = _yaml_mapping(path)
    base = Path(path).resolve().parent
    for key in TASK_PATH_KEYS:
        if data.get(key) is not None:
            data[key] = _resolve(base, data[key])
    for key in ("feature_names", "input_columns"):
        if data.get(key) is not None:
            data[key] = tuple(str(v) for v in data[key])
    data.pop("description", None)  # free-text notes for humans; never shown to the agent
    return TaskSpec(**data)


def load_settings(path: Path, **overrides) -> RunSettings:
    data = _yaml_mapping(path)
    base = Path(path).resolve().parent
    llm = LLMSettings(**(data.pop("llm", None) or {}))
    # Environment variables let a user switch model/endpoint without editing files.
    llm = replace(llm, model=os.environ.get("SUPERAGENT_MODEL", llm.model),
                  base_url=os.environ.get("SUPERAGENT_BASE_URL", llm.base_url))
    settings = {
        **data,
        "budget_rmb": Decimal(str(data.get("budget_rmb", "20"))),
        "soft_budget_rmb": Decimal(str(data.get("soft_budget_rmb", "18"))),
        "output_dir": _resolve(base, data.get("output_dir", "../outputs")),
        "price_file": _resolve(base, data.get("price_file", "model_prices.yaml")),
        "llm": llm,
    }
    settings.update({k: v for k, v in overrides.items() if v is not None})
    return RunSettings(**settings)
