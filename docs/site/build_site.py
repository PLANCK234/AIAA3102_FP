"""Build the project page docs/site/index.html from template.html and the run logs.

    python docs/site/build_site.py

The page embeds only numbers from docs/paper/claims.json and docs/report/data/runs.json, plus the agent's
own decision reasons quoted from the event logs of the two submitted runs.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FINAL = {"coupon": "20261121-120449-coupon-222314", "headlines": "20261121-120449-headlines-2caf95"}
NAMES = {"hist_gradient_boosting": "Gradient boosting", "random_forest": "Random forest", "extra_trees": "Extra trees",
         "transformer_finetune": "Fine-tuned transformer", "soft_voting_ensemble": "Ensemble"}
VERSIONS = {"20261116-0809": "early", "20261116-0812": "early", "20261116-0816": "early", "20261116-0839": "early",
            "20261116-0912": "v1", "20261116-1123": "v2", "20261116-1220": "v2", "20261116-1230": "v2",
            "20261116-1447": "v3", "20261116-1448": "v3", "20261116-2318": "v4", "20261118-1710": "v4b",
            "20261120-0619": "v5", "20261121-0504": "v6", "20261121-0739": "v6", "20261121-1011": "v7",
            "20261121-1204": "v8"}


def first_sentences(text, limit=260):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out = ""
    for p in parts:
        if len(out) + len(p) > limit and out:
            break
        out = (out + " " + p).strip()
    return out if len(out) <= limit + 80 else out[:limit].rsplit(" ", 1)[0] + "…"


def describe(e):
    p = e["params"]
    if e["algorithm"] == "transformer_finetune":
        bits = [p.get("model_name"), f"lr {p.get('learning_rate'):g}", f"{p.get('epochs')} epochs",
                f"max_length {p.get('max_length')}", "pair-swap on" if p.get("pair_swap_augmentation") else "pair-swap off"]
    else:
        bits = []
    if e["feature_code"]:
        bits.append("LLM-written features")
    if e["search"]:
        bits.append("Optuna search")
    return ", ".join(b for b in bits if b)


def main():
    data = json.loads((ROOT / "docs/report/data/runs.json").read_text(encoding="utf-8"))
    claims = {k: v["shown"] for k, v in json.loads((ROOT / "docs/paper/claims.json").read_text(encoding="utf-8")).items()}
    runs = {r["run"]: r for r in data["runs"]}
    trajectories = {}
    for task, run in FINAL.items():
        events = [json.loads(x) for x in (ROOT / "outputs" / run / "events.jsonl").open(encoding="utf-8")]
        reasons = [e["decision"].get("reason", "") for e in events if e["event"] == "agent_decision"]
        r = runs[run]
        trajectories[task] = {
            "rows": data["val_rows"][task], "selected": r["selected"], "test": r["test"], "val": r["val"],
            "cost": r["cost"], "minutes": r["minutes"],
            "stop": first_sentences(reasons[len(r["experiments"])]) if len(reasons) > len(r["experiments"]) else "",
            "experiments": [{"id": e["id"], "model": NAMES[e["algorithm"]], "acc": e["acc"], "detail": describe(e),
                             "why": first_sentences(reasons[i])} for i, e in enumerate(r["experiments"])],
        }
    allruns = [{"v": VERSIONS[r["run"][:13]], "task": r["task"], "val": r["val"], "test": r["test"], "cost": round(r["cost"], 2),
                "final": r["run"] in FINAL.values()} for r in data["runs"]]
    refl = json.loads((ROOT / "docs/paper/data/reflection.json").read_text(encoding="utf-8"))
    base = {t: [{"kind": r["kind"], "test": r["test"]} for r in rows] for t, rows in refl["ablations"].items()}
    payload = {"claims": claims, "runs": trajectories, "all": allruns, "base": base}
    html = (HERE / "template.html").read_text(encoding="utf-8").replace(
        "__DATA__", json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"))
    (HERE / "index.html").write_text(html, encoding="utf-8")
    shutil.copy(ROOT / "report.pdf", HERE / "report.pdf")
    print("index.html", len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
