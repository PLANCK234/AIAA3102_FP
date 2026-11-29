"""Publication figures for the paper (vector PDF, plus 300-dpi PNG for slides and the website).

    python docs/paper/figures.py      ->  docs/paper/figures/*.pdf, *.png

All data come from docs/report/data/{runs,paired}.json, which are extracted from the run logs.
Colours: blue #2a78d6 (coupon) and orange #eb6834 (headlines), a colour-blind-safe pair; every
series also differs by marker shape, so the figures survive greyscale printing.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "figures"
DATA = json.loads((ROOT / "docs/report/data/runs.json").read_text(encoding="utf-8"))
PAIRED = {r["run"]: r for r in json.loads((ROOT / "docs/report/data/paired.json").read_text(encoding="utf-8"))}
RUNS = {r["run"]: r for r in DATA["runs"]}
VAL, TEST = DATA["val_rows"], DATA["test_rows"]
FINAL = {"coupon": "20261121-120449-coupon-222314", "headlines": "20261121-120449-headlines-2caf95"}
V1H = "20261116-091200-headlines-ec4b1a"
COL = {"coupon": "#2a78d6", "headlines": "#eb6834"}
MARK = {"coupon": "o", "headlines": "s"}
INK, MUTED, GRID, RED = "#1b1b1b", "#6b6b6b", "#e3e3e3", "#b2182b"
ONE, TWO = 3.25, 6.75  # column widths in inches (two-column layout)
VERSION = {"20261116-0809": "early", "20261116-0812": "early", "20261116-0816": "early", "20261116-0839": "early",
           "20261116-0912": "v1", "20261116-1123": "v2", "20261116-1220": "v2", "20261116-1230": "v2",
           "20261116-1447": "v3", "20261116-1448": "v3", "20261116-2318": "v4", "20261118-1710": "v4b",
           "20261120-0619": "v5", "20261121-0504": "v6", "20261121-0739": "v6", "20261121-1011": "v7",
           "20261121-1204": "v8"}


def version(run):
    return VERSION[run[:13]]


def style():
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["STIXGeneral", "Times New Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.8, "axes.linewidth": 0.6,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK, "axes.labelcolor": INK,
        "xtick.color": INK, "ytick.color": INK, "legend.frameon": False, "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02, "pdf.fonttype": 42, "lines.linewidth": 1.0,
    })


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)


def se(p, n):
    return math.sqrt(p * (1 - p) / n)


def wilson(p, n, z=1.959964):
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def trajectories():
    """Validation accuracy of each experiment in the two submitted runs."""
    fig, axes = plt.subplots(1, 2, figsize=(TWO, 2.45), gridspec_kw={"wspace": 0.22})
    names = {"hist_gradient_boosting": "gradient boosting", "random_forest": "random forest",
             "extra_trees": "extra trees", "transformer_finetune": "fine-tuned transformer"}
    marks = {"hist_gradient_boosting": "o", "random_forest": "^", "extra_trees": "D", "transformer_finetune": "o"}
    for ax, (task, run) in zip(axes, FINAL.items(), strict=True):
        r = RUNS[run]
        col, lo = COL[task], (0.735 if task == "coupon" else 0.69)
        ids = [e["id"] for e in r["experiments"]]
        acc = [e["acc"] for e in r["experiments"]]
        best = max(acc)
        s = se(best, VAL[task])
        ax.axhspan(best - s, best, color=col, alpha=0.12, lw=0, label=r"within 1 SE of best")
        run_best, b = [], -1
        for a in acc:
            b = max(b, a)
            run_best.append(b)
        start = next(i for i, a in enumerate(acc) if a >= lo)
        ax.step(ids[start:], run_best[start:], where="post", color=MUTED, lw=0.8, ls="--", label="best so far")
        seen = set()
        for e in r["experiments"]:
            if e["acc"] < lo:
                ax.annotate(f"{e['acc']:.3f}", xy=(e["id"], lo), xytext=(e["id"], lo + 0.012), ha="center", va="bottom",
                            fontsize=6.5, color=RED, arrowprops={"arrowstyle": "->", "color": RED, "lw": 0.7})
                continue
            lab = names[e["algorithm"]] if e["algorithm"] not in seen else None
            seen.add(e["algorithm"])
            ax.plot(e["id"], e["acc"], marks[e["algorithm"]], ms=4.2, mfc=col if e["algorithm"] != "extra_trees" and
                    e["algorithm"] != "random_forest" else "white", mec=col, mew=0.9, label=lab, zorder=3)
        sel = next(e for e in r["experiments"] if e["id"] == r["selected"])
        ax.plot(sel["id"], sel["acc"], "o", ms=9, mfc="none", mec=INK, mew=0.9, label="delivered", zorder=4)
        ax.set_ylim(lo, best + 0.012)
        ax.set_xticks(ids)
        ax.set_xlim(0.4, len(ids) + 0.6)
        ax.set_xlabel("experiment")
        ax.grid(axis="y", color=GRID, lw=0.5)
        ax.set_title(f"({'a' if task == 'coupon' else 'b'}) {'Coupon' if task == 'coupon' else 'Headlines'}: "
                     f"test {r['test']:.4f}", loc="left")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3, handlelength=1.4, columnspacing=1.0)
    axes[0].set_ylabel("validation accuracy")
    save(fig, "fig_trajectories")


def v1():
    """Version 1 on the headline task: 41 experiments with seed re-runs and ensembles."""
    r = RUNS[V1H]
    fig, ax = plt.subplots(figsize=(ONE, 2.15))
    lo = 0.64
    best, b = [], -1
    for e in r["experiments"]:
        b = max(b, e["acc"])
        best.append(b)
    ax.step([e["id"] for e in r["experiments"]], best, where="post", color=COL["headlines"], lw=1.0, label="best so far")
    for e in r["experiments"]:
        a = e["acc"]
        if a < lo:
            ax.annotate(f"{a:.2f}", xy=(e["id"], lo), xytext=(e["id"], lo + 0.02), ha="center", fontsize=6, color=RED,
                        arrowprops={"arrowstyle": "->", "color": RED, "lw": 0.6})
        elif e["algorithm"] == "soft_voting_ensemble":
            ax.plot(e["id"], a, "s", ms=3.4, color=INK, zorder=3)
        elif e["seed"] != 42:
            ax.plot(e["id"], a, "o", ms=3.4, mfc="white", mec=COL["headlines"], mew=0.8, zorder=3)
        else:
            ax.plot(e["id"], a, "o", ms=3.0, color="#a6a6a6", zorder=2)
    ax.axhline(r["test"], color=INK, lw=0.8, ls=":")
    ax.set_ylim(lo, 0.815)
    ax.set_xlim(0, len(r["experiments"]) + 1)
    ax.set_xlabel("experiment")
    ax.set_ylabel("validation accuracy")
    ax.grid(axis="y", color=GRID, lw=0.5)
    handles = [Line2D([], [], marker="o", ls="", ms=3, color="#a6a6a6", label="default seed"),
               Line2D([], [], marker="o", ls="", ms=3.4, mfc="white", mec=COL["headlines"], label="changed seed"),
               Line2D([], [], marker="s", ls="", ms=3.4, color=INK, label="ensemble"),
               Line2D([], [], color=COL["headlines"], label="best so far"),
               Line2D([], [], color=INK, ls=":", label=f"test acc. of delivered model ({r['test']:.4f})")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, columnspacing=0.8, handlelength=1.4)
    save(fig, "fig_v1")


def val_test():
    """Validation score of the delivered model against its test score, for every completed formal run."""
    fig, ax = plt.subplots(figsize=(ONE, 2.6))
    lo, hi = 0.69, 0.80
    ax.plot([lo, hi], [lo, hi], color=MUTED, lw=0.7, ls="--")
    ax.text(0.712, 0.718, "test = validation", rotation=45, fontsize=6.3, color=MUTED, ha="center", va="center")
    for task in ("coupon", "headlines"):
        rows = [r for r in DATA["runs"] if r["task"] == task and r["test"] is not None]
        for r in rows:
            e = 1.959964 * se(r["test"], TEST[task])
            final = r["run"] == FINAL[task]
            ax.errorbar(r["val"], r["test"], yerr=e, fmt=MARK[task], ms=6 if final else 3.6, color=COL[task],
                        mfc=COL[task] if final else "white", mew=0.9, elinewidth=0.6, capsize=0, zorder=4 if final else 3)
        ax.plot([], [], MARK[task], ms=3.6, mfc="white", mec=COL[task], label=f"{task} ({len(rows)} runs)")
    ax.plot([], [], "o", ms=6, color=INK, label="submitted runs (filled)")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal")
    ax.set_xlabel("validation accuracy of delivered model")
    ax.set_ylabel("test accuracy (95% CI)")
    ax.grid(color=GRID, lw=0.5)
    ax.legend(loc="lower right")
    save(fig, "fig_val_test")


def paired():
    """Paired test-set difference, submitted run minus each other completed run, with 95% CI."""
    fig, axes = plt.subplots(1, 2, figsize=(TWO, 2.35), sharex=False, gridspec_kw={"wspace": 0.55})
    for ax, task in zip(axes, ("coupon", "headlines"), strict=True):
        rows = [r for r in DATA["runs"] if r["task"] == task and r["run"] in PAIRED]
        n = TEST[task]
        for i, r in enumerate(rows):
            p = PAIRED[r["run"]]
            b, c = p["final_only"], p["other_only"]
            d = (b - c) / n
            half = 1.959964 * math.sqrt(max(b + c - (b - c) ** 2 / n, 0)) / n
            y = len(rows) - 1 - i
            strong = p["p"] < 0.05
            ax.plot([d - half, d + half], [y, y], color=COL[task], lw=1.0)
            ax.plot(d, y, MARK[task], ms=4, color=COL[task], mfc=COL[task] if strong else "white", mew=0.9)
            ax.text(1.02, y, f"{p['p']:.3f}" if p["p"] >= 0.001 else "<0.001", transform=ax.get_yaxis_transform(),
                    fontsize=6.2, va="center", color=INK if strong else MUTED)
        ax.axvline(0, color=INK, lw=0.6)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([f"{version(r['run'])}  {r['run'][4:8]}-{r['run'][9:13]}" for r in reversed(rows)], fontsize=6.3)
        ax.set_xlabel("submitted minus other (test accuracy)")
        ax.text(1.02, len(rows) - 0.3, "$p$", transform=ax.get_yaxis_transform(), fontsize=6.5, va="bottom")
        ax.grid(axis="x", color=GRID, lw=0.5)
        ax.set_title(f"({'a' if task == 'coupon' else 'b'}) {'Coupon' if task == 'coupon' else 'Headlines'}", loc="left")
    save(fig, "fig_paired")


def cost():
    """LLM cost of every formal run, in launch order."""
    fig, ax = plt.subplots(figsize=(ONE, 1.75))
    for i, r in enumerate(DATA["runs"]):
        done = r["test"] is not None
        ax.bar(i, r["cost"], width=0.78, color=COL[r["task"]] if done else "white", edgecolor=COL[r["task"]],
               lw=0.7, hatch=None if done else "////")
    ax.axhline(20, color=RED, lw=0.8, ls="--")
    ax.text(-0.4, 20.4, "cap: 20 RMB per task", fontsize=6.3, color=RED, ha="left")
    last, ticks, labels = None, [], []
    for i, r in enumerate(DATA["runs"]):
        if version(r["run"]) != last:
            ticks.append(i)
            labels.append(version(r["run"]))
            last = version(r["run"])
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, fontsize=6.3)
    ax.set_ylim(0, 23)
    ax.set_ylabel("LLM cost (RMB)")
    ax.grid(axis="y", color=GRID, lw=0.5)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COL["coupon"], label="coupon"),
               plt.Rectangle((0, 0), 1, 1, color=COL["headlines"], label="headlines"),
               plt.Rectangle((0, 0), 1, 1, fc="white", ec=MUTED, hatch="////", label="no test result")]
    ax.legend(handles=handles, loc="lower center", ncol=3, columnspacing=0.8, handlelength=1.0, bbox_to_anchor=(0.5, 1.02))
    save(fig, "fig_cost")


def baselines():
    """Test accuracy of the agent, all other formal runs, and the two no-LLM baselines."""
    path = Path(__file__).resolve().parent / "data/reflection.json"
    if not path.exists():
        return
    ref = json.loads(path.read_text(encoding="utf-8"))
    fig, axes = plt.subplots(1, 2, figsize=(TWO, 1.85), gridspec_kw={"wspace": 0.38})
    rows = ["LLM agent, submitted", "LLM agent, earlier versions", "rule-based portfolio (no LLM)",
            "random search (no LLM)"]
    for ax, task in zip(axes, ("coupon", "headlines"), strict=True):
        col = COL[task]
        y = {name: len(rows) - 1 - i for i, name in enumerate(rows)}
        final = RUNS[FINAL[task]]
        lo, hi = wilson(final["test"], TEST[task])
        ax.axvspan(lo, hi, color=col, alpha=0.12, lw=0)
        ax.plot(final["test"], y[rows[0]], MARK[task], ms=6, color=col)
        earlier = [r for r in DATA["runs"] if r["task"] == task and r["test"] is not None and r["run"] != FINAL[task]]
        for r in earlier:
            bug = r["run"].startswith("20261118-171005")
            ax.plot(r["test"], y[rows[1]], MARK[task], ms=4, mfc="white", mec=MUTED if bug else col, mew=0.8)
        for r in ref["ablations"][task]:
            ax.plot(r["test"], y[rows[2] if r["kind"] == "rules" else rows[3]], "D" if r["kind"] == "rules" else "^",
                    ms=4.5, mfc="white", mec=INK, mew=0.9)
        ax.set_yticks(list(y.values()))
        ax.set_yticklabels(rows if task == "coupon" else [""] * len(rows), fontsize=6.8)
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_xlabel("test accuracy")
        ax.grid(axis="x", color=GRID, lw=0.5)
        ax.set_title(f"({'a' if task == 'coupon' else 'b'}) {'Coupon' if task == 'coupon' else 'Headlines'}", loc="left")
    save(fig, "fig_baselines")


if __name__ == "__main__":
    style()
    baselines()
    trajectories()
    v1()
    val_test()
    paired()
    cost()
    print("figures in", OUT)
