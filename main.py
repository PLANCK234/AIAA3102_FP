"""General Algorithm SuperAgent — command-line entry point.

    python main.py run --task examples/coupon/task.yaml                   # offline, rule-based planner
    python main.py run --task examples/coupon/task.yaml --planner llm     # LLM decides every step
    python main.py run --task examples/coupon/task.yaml --mode formal     # LLM planner + one test evaluation
    python main.py predict --model outputs/<run>/final_model.joblib --data new.csv --output predictions.csv
    python main.py smoke                                                  # 1-minute self-check on synthetic data
    python main.py llm-test                                               # one real, billed LLM call
    python main.py replay outputs/<run> [...] --flagged-only              # re-ask recorded decisions (billed)
"""

from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_SETTINGS = PROJECT_ROOT / "configs" / "settings.yaml"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Autonomous classification agent (tabular, text, image)")
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="Run the agent on one task file")
    run.add_argument("--task", type=Path, required=True, help="Task YAML, e.g. examples/coupon/task.yaml")
    run.add_argument("--settings", type=Path, default=DEFAULT_SETTINGS)
    run.add_argument("--mode", choices=("development", "formal"))
    run.add_argument("--planner", choices=("rules", "llm"))
    run.add_argument("--max-experiments", type=int)
    run.add_argument("--max-minutes", type=float)
    run.add_argument("--evaluate-test", action="store_true",
                     help="Development runs skip the test split unless this flag is given")
    run.add_argument("--no-refit", action="store_true", help="Deliver the selected model without refitting")
    run.add_argument("--output-dir", type=Path)

    predict = commands.add_parser("predict", help="Predict with a saved model (no training)")
    predict.add_argument("--model", type=Path, required=True)
    predict.add_argument("--data", type=Path, required=True, help="CSV, TSV, NPY features or image folder")
    predict.add_argument("--output", type=Path, required=True)

    smoke = commands.add_parser("smoke", help="Quick offline self-check on synthetic data")
    smoke.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "outputs" / "smoke")

    replay = commands.add_parser("replay", help="Re-ask recorded planner decisions with the current prompts")
    replay.add_argument("runs", type=Path, nargs="+", help="Run folders containing events.jsonl")
    replay.add_argument("--settings", type=Path, default=DEFAULT_SETTINGS)
    replay.add_argument("--flagged-only", action="store_true",
                        help="Only states whose recorded decision made a known mistake (seed re-run, ...)")
    replay.add_argument("--steps", help="Comma-separated decision numbers, e.g. 3,5")
    replay.add_argument("--budget", type=float, default=3.0, help="LLM budget for the whole replay in RMB")
    replay.add_argument("--max-experiments", type=int, help="Show states under this cap instead of the run's own")

    probe = commands.add_parser("llm-test", help="Send one billed request to check the LLM connection")
    probe.add_argument("--settings", type=Path, default=DEFAULT_SETTINGS)
    return parser


def command_run(args) -> int:
    from runtime.config import load_settings, load_task
    from runtime.runner import run_task

    planner = args.planner or ("llm" if args.mode == "formal" else None)
    settings = load_settings(args.settings, mode=args.mode, planner=planner, max_experiments=args.max_experiments,
                             max_run_minutes=args.max_minutes, output_dir=args.output_dir,
                             evaluate_test=True if args.evaluate_test else None,
                             final_refit=False if args.no_refit else None)
    task = load_task(args.task)
    outcome = run_task(task, settings, task_label=args.task.stem)
    selected = outcome.selected
    print(f"\nrun folder: {outcome.run_dir}")
    print(f"selected experiment #{selected.experiment_id}: validation {task.metric} = "
          f"{selected.validation_metrics[task.metric]:.4f}")
    if outcome.test_metrics:
        print(f"test {task.metric} = {outcome.test_metrics[task.metric]:.4f}")
    print(f"LLM cost: {outcome.summary['llm_usage']['cost_rmb']} RMB; report: {outcome.run_dir / 'report.md'}")
    return 0


def command_predict(args) -> int:
    from tools.data_loading import load_prediction_input
    from tools.training import load_classifier, predict_split

    classifier = load_classifier(args.model)
    split = load_prediction_input(args.data, classifier.feature_names, classifier.target_column)
    predictions, metrics = predict_split(classifier, split)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(args.output, index=False)
    print(f"wrote {len(predictions)} predictions to {args.output}")
    if metrics:
        print("metrics (labels found in the input): " + ", ".join(f"{k}={v:.4f}" for k, v in metrics.items()))
    return 0


def command_smoke(args) -> int:
    """Synthetic tabular task through the whole pipeline with the offline planner."""
    import numpy as np
    import pandas as pd
    from sklearn.datasets import make_classification

    from runtime.config import RunSettings
    from runtime.runner import run_task
    from runtime.schemas import TaskSpec

    data_dir = args.output_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    features, labels = make_classification(n_samples=600, n_features=6, n_informative=4, random_state=0)
    frame = pd.DataFrame(features, columns=[f"x{i}" for i in range(6)])
    frame["color"] = np.where(frame["x0"] > 0, "red", "blue")
    frame.loc[::13, "color"] = None
    frame["label"] = labels
    paths = {}
    for name, rows in (("train", slice(0, 400)), ("val", slice(400, 500)), ("test", slice(500, 600))):
        paths[name] = data_dir / f"{name}.csv"
        frame.iloc[rows].to_csv(paths[name], index=False)
    task = TaskSpec("tabular", "binary", "accuracy", "label", paths["train"], paths["val"], paths["test"])
    settings = RunSettings(max_experiments=3, max_run_minutes=5, output_dir=args.output_dir / "runs",
                           evaluate_test=True)
    outcome = run_task(task, settings, task_label="smoke")
    print(f"\nsmoke test passed: test accuracy {outcome.test_metrics['accuracy']:.3f}, folder {outcome.run_dir}")
    return 0


def command_replay(args) -> int:
    from decimal import Decimal

    from runtime.config import load_settings
    from runtime.replay import run_replay

    settings = load_settings(args.settings, planner="llm")
    steps = {int(x) for x in args.steps.split(",")} if args.steps else None
    out, rows = run_replay(args.runs, settings, budget_rmb=Decimal(str(args.budget)), flagged=args.flagged_only,
                           steps=steps, max_experiments=args.max_experiments)
    for row in rows:
        old, new = row["recorded"], row["replayed"] or {}
        print(f"{row['run'][:30]:30} step {row['step']:>2}: recorded {_short(old)} -> replayed "
              f"{_short(new) if new else 'FAILED ' + str(row['error'])}")
    print(f"\nreplay folder: {out}")
    return 0


def _short(item: dict) -> str:
    if item.get("action") != "experiment":
        return f"stop({item.get('stop_condition')})"
    flags = ",".join(item.get("flags") or []) or "ok"
    return f"{item['algorithm']}[{item['change_type']}] {flags}"


def command_llm_test(args) -> int:
    from agent.llm_client import ChatCompletionClient
    from runtime.budget import BudgetManager
    from runtime.config import load_settings
    from runtime.logger import ExperimentLogger

    settings = load_settings(args.settings)
    logger = ExperimentLogger(PROJECT_ROOT / "outputs" / "llm-test" / "events.jsonl")
    budget = BudgetManager(settings.price_file, settings.budget_rmb)
    client = ChatCompletionClient(settings.llm.model, budget, logger, base_url=settings.llm.base_url, max_calls=1)
    reply = client.complete("You are a helpful assistant.", "Reply with exactly the word OK.", max_output_tokens=512)
    print(f"model={settings.llm.model} reply={reply.text.strip()[:40]!r} input_tokens={reply.input_tokens} "
          f"output_tokens={reply.output_tokens} cost_rmb={budget.spent_rmb}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # LLM text may contain characters the console code page lacks
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", category=UserWarning)
    warnings.filterwarnings("ignore", category=FutureWarning)
    args = build_parser().parse_args(argv)
    handlers = {"run": command_run, "predict": command_predict, "smoke": command_smoke, "llm-test": command_llm_test,
                "replay": command_replay}
    return handlers[args.command](args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, RuntimeError, FileNotFoundError) as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(2) from None
