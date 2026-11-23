"""Figures for the report and the slides, drawn from the real run logs in outputs/.

Run from the repository root:  python docs/report/figures.py
Needs matplotlib (already a project dependency). Writes PNGs to docs/report/figures/.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "figures"

# Final formal runs of the submitted version (main da000c6, max 12 experiments).
FINAL_RUNS = {
    "Coupon (tabular)": "20261121-120449-coupon-222314",
    "Headlines CTR (text pair)": "20261121-120449-headlines-2caf95",
}
VALIDATION_ROWS = {"Coupon (tabular)": 2030, "Headlines CTR (text pair)": 940}

# Formal runs of each development version (docs/experiment_summary.md).
VERSIONS = [  # label, coupon (test acc, cost RMB, experiments), headlines (...); one run per version,
    # every formal run is listed in the report's appendix B.
    ("v1 one call\nper step", (0.7828, 11.54, 50), (0.7645, 10.41, 41)),
    ("v2 reviews +\nfeature code", (0.7765, 4.09, 5), None),
    ("v3 + Optuna", (0.7718, 18.87, 13), (0.7550, 17.09, 14)),
    ("v4 1-SE rule,\nnoise, wrap-up", (0.7714, 13.75, 7), (0.7525, 8.95, 7)),
    ("v5 explore +\nfact check", None, (0.7525, 9.41, 7)),
    ("v6 lessons +\nstreaming", (0.7710, 5.83, 5), (0.7556, 4.62, 5)),
    ("v7 1 review,\nno weak models", (0.7639, 4.00, 5), (0.7540, 3.18, 5)),
    ("v8 final\n<=12 exp.", (0.7718, 8.98, 9), (0.7522, 8.56, 12)),
]
TEST_ROWS = {"coupon": 2537, "headlines": 3232}

INK, MUTED, GRID = "#1f2933", "#616e7c", "#d9dee4"
BLUE, ORANGE, GREEN, RED = "#2f6fb2", "#d9822b", "#3c8d5a", "#c0392b"


def _style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                         "axes.spines.top": False, "axes.spines.right": False})


def load_trajectory(run: str) -> tuple[list[dict], int | None]:
    events = [json.loads(line) for line in (ROOT / "outputs" / run / "events.jsonl").open(encoding="utf-8")]
    rows, selected = [], None
    for e in events:
        if e["event"] == "experiment_result":
            x, r = e["experiment"], e["result"]
            rows.append({"id": e["experiment_id"], "algorithm": x["algorithm"],
                         "accuracy": (r.get("validation_metrics") or {}).get("accuracy"),
                         "notes": r.get("notes") or ""})
        if e["event"] == "model_selected":
            selected = e["experiment_id"]
    return rows, selected


def architecture(path: Path):
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")

    def box(x, y, w, h, title, lines, color):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    fc=color + "18", ec=color, lw=1.4))
        ax.text(x + w / 2, y + h - 2.4, title, ha="center", va="top", fontsize=10.5, weight="bold", color=INK)
        ax.text(x + w / 2, y + h - 6.2, "\n".join(lines), ha="center", va="top", fontsize=8.3, color=INK,
                linespacing=1.35)

    def arrow(a, b, text="", rad=0.0, offset=(0, 1.4)):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, lw=1.2, color=MUTED,
                                     connectionstyle=f"arc3,rad={rad}"))
        if text:
            ax.text((a[0] + b[0]) / 2 + offset[0], (a[1] + b[1]) / 2 + offset[1], text, ha="center",
                    fontsize=7.8, color=MUTED, style="italic")

    box(1, 36, 22, 21, "Task + data", ["task YAML: modality, type,", "metric, file paths", "(no task name or",
                                       "description reaches the agent)", "train / val only until the end"], MUTED)
    box(28, 36, 30, 21, "ML engine  tools/ + models/", ["data profile (train rows only)",
                                                         "algorithm catalog (6 families)",
                                                         "train / tune (Optuna on train CV)",
                                                         "diagnostics, feature-code check",
                                                         "save / reload / predict"], GREEN)
    box(66, 36, 32, 21, "Agent  agent/", ["1 research review -> candidates",
                                          "fact check of quoted evidence",
                                          "decision: ONE next experiment or stop",
                                          "controller hard rules, rule fallback",
                                          "research notes carried forward"], BLUE)
    box(28, 4, 30, 25, "Runtime  runtime/runner.py", ["only module importing both sides",
                                                       "experiment loop + time limit",
                                                       "1-SE model selection",
                                                       "refit on train+val (sklearn)",
                                                       "test evaluated exactly once",
                                                       "report.md, summary.json"], ORANGE)
    box(66, 4, 32, 25, "LLM client + budget", ["DeepSeek-V4-Pro (released 2026-08-13)",
                                               "worst-case cost reserved before send",
                                               "booked from provider token usage",
                                               "unknown usage -> booked at upper bound",
                                               "20 RMB hard cap, 18 RMB wrap-up",
                                               "every call in events.jsonl"], RED)
    box(1, 4, 22, 25, "Deliverables", ["final_model.joblib", "test_predictions.csv",
                                        "events.jsonl (audit)", "report.md",
                                        "python main.py predict"], MUTED)
    arrow((23, 46), (28, 46), "load")
    arrow((58.5, 50), (65.5, 50), "state", offset=(0, 1.2))
    arrow((65.5, 42), (58.5, 42), "decision", offset=(0, -3.0))
    arrow((43, 36), (43, 29.5), "results,\ndiagnostics", offset=(6, -1))
    arrow((72, 36), (72, 29.5), "prompts", offset=(4, -0.6))
    arrow((65.5, 16), (58.5, 16), "cost", offset=(0, 1.2))
    arrow((28, 16), (23, 16), "", offset=(0, 1))
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def trajectories(path: Path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9))
    colors = {"hist_gradient_boosting": BLUE, "random_forest": GREEN, "extra_trees": ORANGE,
              "transformer_finetune": BLUE, "soft_voting_ensemble": RED}
    names = {"hist_gradient_boosting": "gradient boosting", "random_forest": "random forest",
             "extra_trees": "extra trees", "transformer_finetune": "transformer fine-tune",
             "soft_voting_ensemble": "ensemble"}
    for ax, (task, run) in zip(axes, FINAL_RUNS.items(), strict=True):
        rows, selected = load_trajectory(run)
        ids = [r["id"] for r in rows]
        acc = [r["accuracy"] for r in rows]
        best = max(a for a in acc if a is not None)
        se = math.sqrt(best * (1 - best) / VALIDATION_ROWS[task])
        ax.axhspan(best - se, best, color=GRID, alpha=0.6, lw=0, label="within 1 SE of best")
        running, top = [], None
        for a in acc:
            top = a if top is None or a > top else top
            running.append(top)
        start = next(i for i, a in enumerate(acc) if a >= best - 0.09)  # skip collapsed openers
        ax.step(ids[start:], running[start:], where="post", color=MUTED, lw=1, ls="--", label="best so far")
        seen = set()
        for r in rows:
            label = names[r["algorithm"]] if r["algorithm"] not in seen else None
            seen.add(r["algorithm"])
            ax.scatter(r["id"], r["accuracy"], s=46, color=colors.get(r["algorithm"], MUTED), zorder=3,
                       label=label, edgecolor="white", lw=0.8)
        sel = next(r for r in rows if r["id"] == selected)
        ax.scatter(sel["id"], sel["accuracy"], s=170, facecolor="none", edgecolor=INK, lw=1.4, zorder=4,
                   label="selected")
        ax.set_title(task, fontsize=10.5, color=INK, loc="left")
        ax.set_xlabel("experiment"); ax.set_ylabel("validation accuracy")
        ax.set_xticks(ids)
        ax.grid(axis="y", color=GRID, lw=0.6)
        low = min(a for a in acc if a is not None)
        ax.set_ylim(min(low - 0.01, best - 0.06), best + 0.02)
        if low < best - 0.1:  # collapsed runs: mark them at the bottom edge instead of squashing the axis
            ax.set_ylim(best - 0.09, best + 0.02)
            for r in rows:
                if r["accuracy"] is not None and r["accuracy"] < best - 0.09:
                    ax.annotate(f"{r['accuracy']:.3f}\n(collapsed)", (r["id"], best - 0.09),
                                xytext=(0, 12), textcoords="offset points", ha="center", fontsize=7.2,
                                color=RED, arrowprops={"arrowstyle": "-|>", "color": RED, "lw": 0.8})
        ax.legend(fontsize=7.4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def versions(path: Path):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw={"width_ratios": [1.45, 1]})
    xs = range(len(VERSIONS))
    for key, col, color, shift in (("coupon", 1, BLUE, -0.09), ("headlines", 2, ORANGE, 0.09)):
        pts = [(i + shift, v[col][0]) for i, v in enumerate(VERSIONS) if v[col]]
        se = [math.sqrt(a * (1 - a) / TEST_ROWS[key]) for _, a in pts]
        ax.errorbar([p[0] for p in pts], [p[1] for p in pts], yerr=se, fmt="o", color=color, capsize=3,
                    ms=5, lw=1, label=f"{'Coupon' if key == 'coupon' else 'Headlines'} test acc. (+/-1 SE)")
    ax.set_xticks(list(xs)); ax.set_xticklabels([v[0].split()[0] for v in VERSIONS], fontsize=8)
    ax.set_xlabel("development version (see table)")
    ax.set_ylabel("test accuracy"); ax.grid(axis="y", color=GRID, lw=0.6)
    ax.legend(fontsize=7.6, frameon=False, loc="upper right")
    ax.set_title("Test accuracy of each formal run", fontsize=10.5, loc="left")

    width = 0.38
    for key, col, color, shift in (("Coupon", 1, BLUE, -width / 2), ("Headlines", 2, ORANGE, width / 2)):
        vals = [(i + shift, v[col][1]) for i, v in enumerate(VERSIONS) if v[col]]
        bx.bar([p[0] for p in vals], [p[1] for p in vals], width=width, color=color, label=key)
    bx.axhline(20, color=RED, lw=1, ls="--"); bx.text(len(VERSIONS) - 0.5, 20.4, "20 RMB cap", ha="right",
                                                       fontsize=7.6, color=RED)
    bx.set_xticks(list(xs)); bx.set_xticklabels([v[0].split()[0] for v in VERSIONS], fontsize=8)
    bx.set_ylabel("LLM cost per task (RMB)"); bx.set_ylim(0, 22); bx.grid(axis="y", color=GRID, lw=0.6)
    bx.legend(fontsize=7.6, frameon=False, loc="center right")
    bx.set_title("LLM cost of each formal run", fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    _style()
    OUT.mkdir(parents=True, exist_ok=True)
    architecture(OUT / "architecture.png")
    trajectories(OUT / "trajectories.png")
    versions(OUT / "versions.png")
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
