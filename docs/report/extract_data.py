"""Collect every number used in the report from the run logs (outputs/) into data/runs.json."""
import json
import math
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "data" / "runs.json"
TEST_ROWS = {"coupon": 2537, "headlines": 3232}
VAL_ROWS = {"coupon": 2030, "headlines": 940}


def read(path):
    return [json.loads(line) for line in path.open(encoding="utf-8")]


def main():
    runs = []
    for folder in sorted((ROOT / "outputs").glob("2026*")):
        log = folder / "events.jsonl"
        if not log.exists():
            continue
        ev = read(log)
        if ev[0].get("planner") != "llm" or ev[0].get("mode") != "formal":
            continue
        task = "coupon" if "coupon" in folder.name else "headlines"
        done = next((e for e in ev if e["event"] == "run_completed"), None)
        sel = next((e for e in ev if e["event"] == "model_selected"), None)
        usage = [e for e in ev if e["event"] == "llm_call_usage"]
        exps = []
        for e in ev:
            if e["event"] == "experiment_result":
                x, r = e["experiment"], e["result"]
                exps.append({"id": e["experiment_id"], "algorithm": x["algorithm"], "seed": x.get("random_seed"),
                             "status": r["status"], "acc": (r.get("validation_metrics") or {}).get("accuracy"),
                             "seconds": r.get("runtime_seconds"), "feature_code": bool(x.get("feature_code")),
                             "search": bool(x.get("search")), "params": x["parameters"],
                             "notes": (r.get("notes") or "")[:200]})
        minutes = (datetime.fromisoformat(ev[-1]["time_utc"]) - datetime.fromisoformat(ev[0]["time_utc"])).total_seconds() / 60
        count = lambda k: sum(e["event"] == k for e in ev)
        runs.append({"run": folder.name, "task": task, "cap": ev[0]["settings"]["max_experiments"],
                     "experiments": exps, "selected": sel and sel["experiment_id"],
                     "selected_algorithm": sel and sel["algorithm"],
                     "val": sel and sel["validation_metrics"]["accuracy"],
                     "test": done and done["test_metrics"]["accuracy"],
                     "cost": float(usage[-1]["spent_rmb"]) if usage else 0.0, "calls": count("llm_call_started"),
                     "in_tokens": sum(u["input_tokens"] for u in usage), "out_tokens": sum(u["output_tokens"] for u in usage),
                     "minutes": round(minutes, 1), "empty": count("llm_call_empty"),
                     "unresolved": count("llm_call_unresolved"), "fallback": count("planner_fallback"),
                     "rejected": count("planner_reply_rejected") + count("review_rejected"),
                     "se_test": math.sqrt(done["test_metrics"]["accuracy"] * (1 - done["test_metrics"]["accuracy"]) / TEST_ROWS[task]) if done else None})
    other = {}
    for log in sorted((ROOT / "outputs" / "replays").glob("*/events.jsonl")):
        u = [e for e in read(log) if e["event"] == "llm_call_usage"]
        other[log.parent.name] = float(u[-1]["spent_rmb"]) if u else 0.0
    OUT.write_text(json.dumps({"runs": runs, "replays": other, "val_rows": VAL_ROWS, "test_rows": TEST_ROWS}, indent=1), encoding="utf-8")
    return runs, other


if __name__ == "__main__":
    runs, other = main()
    for r in runs:
        best = max((e["acc"] for e in r["experiments"] if e["acc"]), default=None)
        seeds = sorted({e["seed"] for e in r["experiments"]})
        print(r["run"][:52].ljust(52), r["cap"], len(r["experiments"]), "sel", r["selected"], r["selected_algorithm"],
              "val", r["val"] and round(r["val"], 4), "test", r["test"] and round(r["test"], 4), "RMB", round(r["cost"], 2),
              "calls", r["calls"], "min", r["minutes"], "empty", r["empty"], "unres", r["unresolved"], "fb", r["fallback"], "seeds", len(seeds))
    print("formal total", round(sum(r["cost"] for r in runs), 2), "replays", other)
