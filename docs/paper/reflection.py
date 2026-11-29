"""Analyses for the reflection section: pairwise paired tests between all completed formal runs, and the
no-LLM baselines in outputs/ablations. Writes docs/paper/data/reflection.json.

    python docs/paper/reflection.py
"""

from __future__ import annotations

import itertools
import json
import math
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "docs/report/data/runs.json").read_text(encoding="utf-8"))
FAULTY = {"20261118-171005-headlines-f55398"}  # three fine-tunes failed on a mixed-precision bug
FINAL = {"coupon": "20261121-120449-coupon-222314", "headlines": "20261121-120449-headlines-2caf95"}


def clean(values):
    return np.array([str(int(float(v))) for v in values])


def truth(task):
    if task == "coupon":
        return clean(np.load(ROOT / "in_vehicle_coupon_recommendation/y_test.npy", allow_pickle=True))
    return clean(pd.read_csv(ROOT / "headlines_ctr_clean/test.csv")["label_pairwise"])


def correct(folder, y):
    return clean(pd.read_csv(folder / "test_predictions.csv")["prediction"]) == y


def mcnemar(a, b):
    n01, n10 = int((a & ~b).sum()), int((~a & b).sum())
    n, k = n01 + n10, min(n01, n10)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def run_summary(folder):
    s = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    sel = s["selected"]
    return {"run": folder.name, "test": s["test_metrics"]["accuracy"], "val": sel["validation_metrics"]["accuracy"],
            "algorithm": sel["algorithm"], "experiments": len(s["experiments"]), "minutes": s.get("elapsed_minutes")}


def main():
    out = {"pairwise": {}, "ablations": {}}
    for task, scope in (("coupon", "all"), ("headlines", "all"), ("coupon", "v1+"), ("headlines", "v1+")):
        y = truth(task)
        runs = [r for r in DATA["runs"] if r["task"] == task and r["test"] is not None and r["run"] not in FAULTY
                and (scope == "all" or r["run"] >= "20261116-0912")]
        key = task if scope == "all" else f"{task}_v1plus"
        hits = {r["run"]: correct(ROOT / "outputs" / r["run"], y) for r in runs}
        pairs = list(itertools.combinations(hits, 2))
        ps = [mcnemar(hits[a], hits[b]) for a, b in pairs]
        tests = [r["test"] for r in runs]
        out["pairwise"][key] = {
            "runs": len(runs), "pairs": len(pairs), "p_below_05": sum(p < 0.05 for p in ps),
            "p_below_bonf": sum(p < 0.05 / len(pairs) for p in ps), "min_test": min(tests), "max_test": max(tests),
            "sd_test": float(np.std(tests, ddof=1)),
            "se_test": math.sqrt(np.mean(tests) * (1 - np.mean(tests)) / len(y)),
            "exp_corr": float(np.corrcoef([len(r["experiments"]) for r in runs], tests)[0, 1]),
            "cost_corr": float(np.corrcoef([r["cost"] for r in runs], tests)[0, 1]),
        }
        if scope != "all":
            continue
        rows = []
        for folder in sorted((ROOT / "outputs/ablations").glob(f"*-{task}-*")):
            if not (folder / "test_predictions.csv").exists():
                continue
            r = run_summary(folder)
            r["kind"] = "rules" if "-rules-" in folder.name else "random"
            r["p_vs_final"] = mcnemar(hits[FINAL[task]], correct(folder, y))
            r["diff_vs_final"] = float(hits[FINAL[task]].mean() - correct(folder, y).mean())
            rows.append(r)
        out["ablations"][task] = rows
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data/reflection.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
