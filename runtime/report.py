"""Write a human-readable Markdown report for one run (input for the course report)."""

from __future__ import annotations

import json
from pathlib import Path


def _fmt(value) -> str:
    return f"{value:.4f}" if isinstance(value, float) else ("" if value is None else str(value))


def _listed(usage: dict) -> str:
    listed = usage.get("listed_price_per_million_tokens") or {}
    return f"{listed.get('currency')} {listed.get('input')} / {listed.get('output')} per million tokens"


def write_run_report(summary: dict, path: Path) -> Path:
    task, usage, selected = summary["task"], summary["llm_usage"], summary["selected"]
    metric = task["metric"]
    lines = [
        f"# Run {summary['run_id']}",
        "",
        f"- Mode: **{summary['mode']}**, planner: **{summary['planner']}**, "
        f"elapsed: {summary['elapsed_minutes']} min",
        f"- Task: {task['modality']} / {task['task_type']}, metric: `{metric}`",
        f"- Hardware: {json.dumps(summary['hardware'])}",
        "",
        "## Experiments",
        "",
        f"| # | Algorithm | Validation {metric} | Runtime (s) | Status | Reason given by the planner |",
        "|---:|---|---:|---:|---|---|",
    ]
    for item in summary["experiments"]:
        score = item["validation_metrics"].get(metric)
        reason = (item.get("reason") or "").replace("|", "/").replace("\n", " ")
        status = item["status"] if item["status"] == "success" else f"failed: {(item.get('error') or '')[:80]}"
        lines.append(f"| {item['id']} | `{item['algorithm']}` | {_fmt(score)} | {item['runtime_seconds']} | "
                     f"{status} | {reason[:300]} |")
    lines += ["", "Parameters of each experiment:", ""]
    for item in summary["experiments"]:
        note = f" — {item['notes']}" if item.get("notes") else ""
        seed = f" seed {item['random_seed']}" if item.get("random_seed") is not None else ""
        lines.append(f"- #{item['id']} `{item['algorithm']}` {json.dumps(item['parameters'])}{seed}{note}")
        search = (item.get("diagnostics") or {}).get("search")
        if item.get("search"):
            lines.append(f"  - search space: {json.dumps(item['search'])}")
        if search:
            cv = {k: v for k, v in search.items() if k.startswith(("cv_", "best_cv_"))}
            lines.append(f"  - search (train-split CV): {search['trials_completed']} trials, "
                         f"{search['trials_pruned']} pruned, {search['search_seconds']} s; {json.dumps(cv)}; "
                         f"chosen {json.dumps(search['best_parameters'])}")
        fit = (item.get("diagnostics") or {}).get("fit")
        if fit:
            lines.append(f"  - fit: {json.dumps(fit)}")
        versus = (item.get("diagnostics") or {}).get("versus_best")
        if versus:
            lines.append(f"  - versus best: {json.dumps(versus)}")
    for item in summary["experiments"]:
        if item.get("feature_code"):
            lines += ["", f"Feature code of experiment #{item['id']}:", "", "```python",
                      item["feature_code"].rstrip(), "```"]

    notes = summary.get("research_notes") or []
    if notes:
        lines += ["", "## Agent research notes", ""]
        for note in notes:
            lines.append(f"### Before experiment {note['before_experiment']}")
            for number, review in enumerate(note.get("reviews") or [], 1):
                lines += ["", f"Review {number} — bottleneck: {review.get('bottleneck')}", "",
                          (review.get("analysis") or "").strip()]
            lines += ["", f"Decision: {note.get('decision')}", ""]

    stop = summary.get("stop") or {}
    lines += [
        "",
        "## Selection and final model",
        "",
        f"- Stop: {stop.get('stop_condition')} — {stop.get('reason')}",
        f"- Selected experiment #{selected['experiment_id']} (`{selected['algorithm']}`), "
        f"validation {metric} = {_fmt(selected['validation_metrics'].get(metric))}",
        f"- Selection rule: {selected.get('rule', 'highest validation score')}",
        f"- Final model refit on train + validation: {summary['final_refit']}",
        f"- Final model file: `{Path(summary['final_model']).name}`",
    ]
    if summary.get("test_metrics"):
        test = summary["test_metrics"]
        lines.append(f"- **Test {metric} = {_fmt(test.get(metric))}** "
                     f"(all: {', '.join(f'{k} {_fmt(v)}' for k, v in test.items())})")
    else:
        lines.append("- Test split not evaluated in this run")

    lines += ["", "## LLM usage", ""]
    if usage.get("model"):
        price = usage["price_rmb_per_million_tokens"]
        lines += [
            f"- Model: `{usage['model']}`; calls: {usage['calls']}; calls with unknown usage "
            f"(booked at their worst-case cost): {usage.get('calls_booked_at_upper_bound', 0)}",
            f"- Tokens: input {usage['input_tokens']}, output {usage['output_tokens']}",
            f"- Price (RMB per million tokens): input {price['input']}, output {price['output']} "
            f"({'verified' if usage['price_verified'] else 'ESTIMATED, not verified against the official page'})",
            f"- Listed price: {_listed(usage)}; source: {usage['price_source']}",
            f"- **Cost: {usage['cost_rmb']} RMB** of a {usage['budget_rmb']} RMB budget",
        ]
    else:
        lines.append("- No LLM was used (rule-based planner).")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
