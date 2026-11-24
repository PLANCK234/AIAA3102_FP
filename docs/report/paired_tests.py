"""Exact McNemar tests between the submitted run and every other completed formal run of the same task.
Descriptive only: computed after all runs were finished, never used to choose a model."""
import json
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FINAL = {"coupon": "20261121-120449-coupon-222314", "headlines": "20261121-120449-headlines-2caf95"}


def clean(values):
    return np.array([str(int(float(v))) for v in values])


def truth(task):
    if task == "coupon":
        return clean(np.load(ROOT / "in_vehicle_coupon_recommendation/y_test.npy", allow_pickle=True))
    return clean(pd.read_csv(ROOT / "headlines_ctr_clean/test.csv")["label_pairwise"])


def correct(run, y):
    p = pd.read_csv(ROOT / "outputs" / run / "test_predictions.csv")
    return clean(p["prediction"]) == y


def exact_p(b, c):
    n, k = b + c, min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


data = json.loads((Path(__file__).parent / "data/runs.json").read_text(encoding="utf-8"))
out = []
for r in data["runs"]:
    if r["test"] is None or r["run"] == FINAL[r["task"]]:
        continue
    y = truth(r["task"])
    ours, theirs = correct(FINAL[r["task"]], y), correct(r["run"], y)
    b, c = int((ours & ~theirs).sum()), int((~ours & theirs).sum())
    out.append({"run": r["run"], "task": r["task"], "test": r["test"], "check": float(theirs.mean()), "diff": float(ours.mean() - theirs.mean()),
                "final_only": b, "other_only": c, "p": exact_p(b, c)})
    print(r["run"][:40].ljust(40), round(theirs.mean(), 4), "final-other", round(ours.mean() - theirs.mean(), 4), b, c, "p=%.4f" % exact_p(b, c))
(Path(__file__).parent / "data/paired.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
