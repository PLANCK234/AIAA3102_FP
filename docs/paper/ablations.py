"""No-LLM baselines for the reflection section (post-hoc analysis, no LLM calls, no cost).

    python docs/paper/ablations.py rules  <coupon|headlines>
    python docs/paper/ablations.py random <coupon|headlines> <seed> [<seed> ...]

Both baselines use the same pipeline as a formal run (profile, catalogue, at most 12 experiments,
validation-only selection with the one-standard-error rule, refit, a single test evaluation).
Only the planner differs:
  rules   the fixed portfolio of the rule-based planner (agent/planner.py::RuleBasedPlanner);
  random  uniform random experiments from the same catalogue (log-uniform for wide float ranges),
          as in random-search baselines for hyperparameter optimisation.
Runs are written to outputs/ablations/. They were run after the submitted version was frozen and
play no role in its design or selection.
"""

from __future__ import annotations

import math
import random
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from runtime.config import load_settings, load_task  # noqa: E402
from runtime.runner import run_task  # noqa: E402
from runtime.schemas import ENSEMBLE_ALGORITHM, AgentDecision, ExperimentConfig, validate_parameters  # noqa: E402

TASKS = {"coupon": ROOT / "configs/tasks/coupon.yaml", "headlines": ROOT / "configs/tasks/headlines.yaml"}
FIXED = {"device": "auto"}  # a random CPU choice would only measure patience


def sample(spec: dict, rng: random.Random):
    kind = spec.get("type")
    if kind == "float":
        lo, hi = spec["min"], spec["max"]
        if lo > 0 and hi / lo >= 100:
            return math.exp(rng.uniform(math.log(lo), math.log(hi)))
        return rng.uniform(lo, hi)
    if kind == "int":
        return rng.randint(spec["min"], spec["max"])
    if kind == "choice":
        return rng.choice(spec["choices"])
    if kind == "bool":
        return rng.random() < 0.5
    return spec.get("default")


class RandomPlanner:
    """Uniformly random experiments from the catalogue; never stops early."""

    name = "random"

    def __init__(self, seed: int):
        self.seed = seed

    def plan(self, context):
        rng = random.Random(f"{self.seed}:{len(context.history)}")
        algorithms = [a for a in context.algorithm_catalog if a != ENSEMBLE_ALGORITHM]
        for _ in range(200):
            algorithm = rng.choice(algorithms)
            specs = context.algorithm_catalog[algorithm]["parameters"]
            raw = {name: FIXED.get(name, sample(spec, rng)) for name, spec in specs.items()}
            # cross-parameter rule the trainer enforces but the catalogue cannot express
            if "freeze_encoder_epochs" in raw and raw["freeze_encoder_epochs"] >= raw.get("epochs", 1):
                continue
            try:
                parameters = validate_parameters(specs, raw)
            except ValueError:
                continue
            return AgentDecision("experiment", f"random search, seed {self.seed}",
                                 ExperimentConfig(algorithm, parameters, 42, max(30, int(context.remaining_seconds))))
        raise RuntimeError("no valid random configuration found")


def main():
    kind, task_name, seeds = sys.argv[1], sys.argv[2], [int(s) for s in sys.argv[3:]] or [0]
    task = load_task(TASKS[task_name])
    out = ROOT / "outputs" / "ablations"
    if kind == "rules":
        settings = load_settings(ROOT / "configs/settings.yaml", planner="rules", evaluate_test=True, output_dir=out)
        outcome = run_task(task, settings, task_label=f"rules-{task_name}")
        print(outcome.run_dir, outcome.test_metrics)
        return
    settings = load_settings(ROOT / "configs/settings.yaml", planner="rules", evaluate_test=True, output_dir=out)
    for seed in seeds:
        run_settings = replace(settings)
        outcome = run_task(task, run_settings, task_label=f"random{seed}-{task_name}",
                           planner_factory=lambda budget, logger, s=seed: RandomPlanner(s))
        print(outcome.run_dir, outcome.test_metrics)


if __name__ == "__main__":
    main()
