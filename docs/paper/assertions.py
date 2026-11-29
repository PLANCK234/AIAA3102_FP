"""Recompute every number used in the paper from the run logs and save it as an assertion.

    python docs/paper/assertions.py     ->  docs/paper/claims.json, docs/paper/claims.tex

Each assertion has an id, a value, a one-line statement and the evidence it was computed from.
The paper cites numbers only through \\claim{id}; LaTeX stops on an unknown id.
Run from the repository root, after docs/report/extract_data.py.
"""

from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from agent.prompts import change_type, decision_flags  # noqa: E402
from runtime.replay import _config, load_decision_states  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "docs/report/data/runs.json").read_text(encoding="utf-8"))
PAIRED = {r["run"]: r for r in json.loads((ROOT / "docs/report/data/paired.json").read_text(encoding="utf-8"))}
RUNS = {r["run"]: r for r in DATA["runs"]}
VAL, TEST = DATA["val_rows"], DATA["test_rows"]
FINAL = {"coupon": "20261121-120449-coupon-222314", "headlines": "20261121-120449-headlines-2caf95"}
V1 = {"coupon": "20261116-091200-coupon-2a98a5", "headlines": "20261116-091200-headlines-ec4b1a"}
LESSONS_WRITTEN = "20261120-1"  # runs before this prefix were the evidence for the prompt lessons
CLAIMS: dict[str, dict] = {}


def claim(key, value, statement, evidence, fmt=None):
    shown = fmt.format(value) if fmt else str(value)
    CLAIMS[key] = {"value": value, "shown": shown, "statement": statement, "evidence": evidence}


def se(p, n):
    return math.sqrt(p * (1 - p) / n)


def wilson(p, n, z=1.959964):
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def paired_ci(row, n, z=1.959964):
    b, c = row["final_only"], row["other_only"]
    d = (b - c) / n
    half = z * math.sqrt(max(b + c - (b - c) ** 2 / n, 0)) / n
    return d, d - half, d + half


# ------------------------------------------------------------------ data sets
claim("coupon_train", 8117, "Coupon training rows", "in_vehicle_coupon_recommendation/info.json", "{:,}")
claim("coupon_val", VAL["coupon"], "Coupon validation rows", "info.json", "{:,}")
claim("coupon_test", TEST["coupon"], "Coupon test rows", "info.json", "{:,}")
claim("head_train", 8301, "Headline training pairs", "headlines_ctr_clean/README.md", "{:,}")
claim("head_val", VAL["headlines"], "Headline validation pairs", "README.md", "{:,}")
claim("head_test", TEST["headlines"], "Headline test pairs", "README.md", "{:,}")
claim("max_pair_tokens", 86, "Longest headline pair in train+val, roberta-base tokenizer, both headlines",
      "measured 2026-11-23 with transformers AutoTokenizer (also distilroberta-base)")

# ------------------------------------------------------------------ submitted runs
for task, run in FINAL.items():
    r = RUNS[run]
    lo, hi = wilson(r["test"], TEST[task])
    k = "c" if task == "coupon" else "h"
    ev = f"outputs/{run}/events.jsonl, summary.json"
    claim(f"{k}_test", r["test"], f"{task}: test accuracy of the submitted run", ev, "{:.4f}")
    claim(f"{k}_test_lo", lo, f"{task}: lower end of the 95% Wilson interval", "computed", "{:.3f}")
    claim(f"{k}_test_hi", hi, f"{task}: upper end of the 95% Wilson interval", "computed", "{:.3f}")
    claim(f"{k}_val", r["val"], f"{task}: validation accuracy of the delivered model", ev, "{:.4f}")
    claim(f"{k}_cost", r["cost"], f"{task}: LLM cost in RMB", ev, "{:.2f}")
    claim(f"{k}_calls", r["calls"], f"{task}: LLM calls", ev)
    claim(f"{k}_in", r["in_tokens"], f"{task}: input tokens", ev, "{:,}")
    claim(f"{k}_out", r["out_tokens"], f"{task}: output tokens", ev, "{:,}")
    claim(f"{k}_minutes", r["minutes"], f"{task}: wall-clock minutes", ev, "{:.0f}")
    claim(f"{k}_exps", len(r["experiments"]), f"{task}: experiments run", ev)
    claim(f"{k}_sel", r["selected"], f"{task}: id of the delivered experiment", ev)
    claim(f"{k}_trunc", r["empty"], f"{task}: replies truncated at the output limit", ev)
    claim(f"{k}_unres", r["unresolved"], f"{task}: calls with unknown usage", ev)
    claim(f"{k}_seeds", sum(e["seed"] != 42 for e in r["experiments"]), f"{task}: experiments with a non-default seed", ev)
    claim(f"{k}_se_test", se(r["test"], TEST[task]), f"{task}: test standard error", "computed", "{:.4f}")
    best = max(e["acc"] for e in r["experiments"] if e["acc"])
    claim(f"{k}_se_val", se(best, VAL[task]), f"{task}: validation standard error at the best score", "computed", "{:.4f}")
c, h = RUNS[FINAL["coupon"]], RUNS[FINAL["headlines"]]
claim("c_first", c["experiments"][0]["acc"], "coupon exp 1 validation", "events.jsonl", "{:.4f}")
claim("c_two", c["experiments"][1]["acc"], "coupon exp 2 validation", "events.jsonl", "{:.4f}")
claim("c_three", c["experiments"][2]["acc"], "coupon exp 3 validation (venue feature)", "events.jsonl", "{:.4f}")
claim("h_first", h["experiments"][0]["acc"], "headline exp 1 validation (pair-swap off)", "events.jsonl", "{:.4f}")
claim("h_two", h["experiments"][1]["acc"], "headline exp 2 validation (pair-swap on, roberta-base)", "events.jsonl", "{:.4f}")
claim("h_three", h["experiments"][2]["acc"], "headline exp 3 validation (multilingual model)", "events.jsonl", "{:.4f}")
claim("h_ten", h["experiments"][9]["acc"], "headline exp 10 validation", "events.jsonl", "{:.4f}")
claim("h_seven_gain", h["experiments"][6]["acc"] - h["experiments"][1]["acc"], "exp 7 minus exp 2 validation", "computed", "{:.4f}")
claim("h_five_same", int(abs(h["experiments"][4]["acc"] - h["experiments"][1]["acc"]) < 1e-12),
      "exp 5 (max_length 256) scored exactly as exp 2", "events.jsonl")

# ------------------------------------------------------------------ all runs
formal = DATA["runs"]
done = [r for r in formal if r["test"] is not None]
claim("n_runs", len(formal), "formal-mode LLM runs, including aborted ones", "outputs/*/events.jsonl")
claim("n_done", len(done), "formal runs that reached the test evaluation", "computed")
claim("n_exps", sum(len(r["experiments"]) for r in formal), "experiments across all formal runs", "computed")
claim("total_cost", sum(r["cost"] for r in formal), "LLM cost of all formal runs (RMB)", "computed", "{:.2f}")
claim("max_cost", max(r["cost"] for r in formal), "most expensive formal run (RMB)", "computed", "{:.2f}")
claim("replay_cost", sum(DATA["replays"].values()), "LLM cost of the three replays (RMB)", "outputs/replays", "{:.2f}")
claim("aborted", len(formal) - len(done), "formal runs without a test result", "computed")
opt = collections.defaultdict(list)
for r in done:
    opt[r["task"]].append(r["val"] - r["test"])
for task, gaps in opt.items():
    k = "c" if task == "coupon" else "h"
    claim(f"{k}_gap_mean", sum(gaps) / len(gaps), f"{task}: mean validation minus test of delivered models", "computed", "{:+.4f}")
    claim(f"{k}_gap_pos", sum(g > 0 for g in gaps), f"{task}: runs whose validation exceeded test", "computed")
    claim(f"{k}_ndone", len(gaps), f"{task}: completed runs", "computed")

# ------------------------------------------------------------------ v1 and paired tests
v1h, v1c = RUNS[V1["headlines"]], RUNS[V1["coupon"]]
claim("v1_h_exps", len(v1h["experiments"]), "v1 headline experiments", "events.jsonl")
claim("v1_h_seeds", sum(e["seed"] != 42 for e in v1h["experiments"]), "v1 headline experiments with a changed seed", "events.jsonl")
claim("v1_h_val", v1h["val"], "v1 headline validation of the delivered ensemble", "events.jsonl", "{:.4f}")
claim("v1_h_test", v1h["test"], "v1 headline test", "events.jsonl", "{:.4f}")
claim("v1_c_test", v1c["test"], "v1 coupon test", "events.jsonl", "{:.4f}")
claim("v1_h_min", v1h["minutes"], "v1 headline wall-clock minutes", "events.jsonl", "{:.0f}")
for task in ("coupon", "headlines"):
    k = "c" if task == "coupon" else "h"
    row = PAIRED[V1[task]]
    d, lo, hi = paired_ci(row, TEST[task])
    claim(f"{k}_v1_diff", d, f"{task}: submitted minus v1 test accuracy", "docs/report/data/paired.json", "{:+.4f}")
    claim(f"{k}_v1_lo", lo, f"{task}: 95% CI low of the paired difference", "computed", "{:+.4f}")
    claim(f"{k}_v1_hi", hi, f"{task}: 95% CI high of the paired difference", "computed", "{:+.4f}")
    claim(f"{k}_v1_p", row["p"], f"{task}: exact McNemar p, submitted vs v1", "paired.json", "{:.3f}")
    claim(f"{k}_v1_b", row["final_only"], f"{task}: test rows only the submitted run got right", "paired.json")
    claim(f"{k}_v1_c", row["other_only"], f"{task}: test rows only v1 got right", "paired.json")
others = list(PAIRED.values())
claim("n_paired", len(others), "paired comparisons (submitted vs every other completed run)", "paired.json")
claim("n_sig_better", sum(r["diff"] > 0 and r["p"] < 0.05 for r in others), "comparisons where the submitted run was better, p<0.05", "paired.json")
claim("n_sig_worse", sum(r["diff"] < 0 and r["p"] < 0.05 for r in others), "comparisons where the submitted run was worse, p<0.05", "paired.json")
claim("bonferroni", 0.05 / len(others), "Bonferroni threshold for the paired comparisons", "computed", "{:.4f}")

# ------------------------------------------------------------------ evidence behind the prompt lessons
seed, tweak, tf = [], [], []
for r in formal:
    try:
        states = {s.step: s for s in load_decision_states(ROOT / "outputs" / r["run"])}
    except Exception:  # noqa: BLE001 - aborted runs may lack states
        states = {}
    hist, best = [], None
    for e in r["experiments"]:
        cfg = _config({"algorithm": e["algorithm"], "parameters": e["params"], "random_seed": e["seed"]})
        st = states.get(e["id"])
        kind = change_type(cfg, hist, st.context.algorithm_catalog if st else None) if hist else "baseline"
        if best is not None and e["acc"] is not None:
            gain = e["acc"] > best + se(best, VAL[r["task"]])
            (seed if kind == "seed" else tweak if kind == "training" else []).append((r["run"], gain))
        if e["algorithm"] == "transformer_finetune" and e["acc"] is not None:
            tf.append((r["run"], e["params"].get("model_name"), e["params"].get("learning_rate"), e["acc"] < 0.6))
        hist.append(cfg)
        if e["acc"] is not None:
            best = e["acc"] if best is None else max(best, e["acc"])
claim("seed_n", len(seed), "seed re-runs across all formal runs", "change_type over events.jsonl")
claim("seed_gain", sum(g for _, g in seed), "seed re-runs that beat the best by more than one validation SE", "computed")
pre = [g for run, g in tweak if run < LESSONS_WRITTEN]
claim("tweak_n", len(pre), "training-only changes in runs before the lessons were written", "computed")
claim("tweak_gain", sum(pre), "of those, beating the best by more than one validation SE", "computed")
claim("tweak_all_n", len(tweak), "training-only changes in all formal runs", "computed")
claim("tweak_all_gain", sum(g for _, g in tweak), "of those, beating the best by more than one SE", "computed")
base = ("roberta-base", "bert-base-multilingual-cased")
hi_lr = [c for _, m, lr, c in tf if m in base and lr >= 2e-5]
lo_lr = [c for _, m, lr, c in tf if m in base and lr < 2e-5]
claim("col_hi_n", len(hi_lr), "base-size fine-tunes at learning rate >= 2e-5", "computed")
claim("col_hi", sum(hi_lr), "of those, validation accuracy below 0.6 (collapse)", "computed")
claim("col_lo_n", len(lo_lr), "base-size fine-tunes at learning rate < 2e-5", "computed")
claim("col_lo", sum(lo_lr), "of those, collapsed", "computed")

# ------------------------------------------------------------------ recorded decision states and flags
states_n, flagged = 0, collections.Counter()
for r in formal:
    if r["run"] >= LESSONS_WRITTEN:
        continue
    try:
        sts = load_decision_states(ROOT / "outputs" / r["run"])
    except Exception:  # noqa: BLE001
        continue
    for s in sts:
        states_n += 1
        if s.recorded.get("experiment"):
            for f in decision_flags(_config(s.recorded["experiment"]), s.context):
                flagged[f] += 1
claim("states_n", states_n, "decision states recorded in runs before the replay tool", "load_decision_states")
claim("flag_seed", flagged["seed_rerun"], "states flagged as seed re-runs (current checker)", "decision_flags")
claim("flag_streak", flagged["fourth_same_category_without_gain"], "states flagged as fourth same-category change", "decision_flags")
claim("flag_len", flagged["max_length_beyond_inputs"], "states flagged as useless max_length", "decision_flags")
claim("replay_fixed", 6, "replayed mistakes our reading counts as fixed", "outputs/replays/*/replay.json, manual reading")
claim("replay_noop", 2, "replayed answers that raised max_length to no effect", "replay.json")
claim("replay_judge", 1, "replayed answer whose flag we judged wrong", "replay.json")

# ------------------------------------------------------------------ public data (rule-based planner)
for folder, key in (("covtype", "pub_cov"), ("news", "pub_news"), ("cifar", "pub_cifar")):
    s = json.loads(next((ROOT / "outputs/validation_runs").glob(f"*{folder}*/summary.json")).read_text(encoding="utf-8"))
    metric = "accuracy" if folder == "cifar" else "f1_macro"
    claim(key, s["test_metrics"][metric], f"public {folder}: test {metric} (rule-based planner)", "outputs/validation_runs", "{:.4f}")

# ------------------------------------------------------------------ reflection (docs/paper/reflection.py)
REFLECT = json.loads((HERE / "data/reflection.json").read_text(encoding="utf-8"))
for key, k in (("coupon", "c"), ("headlines", "h"), ("coupon_v1plus", "c1"), ("headlines_v1plus", "h1")):
    pw = REFLECT["pairwise"][key]
    ev = "paired exact McNemar tests on test predictions, docs/paper/reflection.py"
    claim(f"{k}_pw_runs", pw["runs"], f"{key}: completed runs compared pairwise", ev)
    claim(f"{k}_pw_pairs", pw["pairs"], f"{key}: run pairs", ev)
    claim(f"{k}_pw_sig", pw["p_below_05"], f"{key}: pairs with p<0.05 (uncorrected)", ev)
    claim(f"{k}_pw_bonf", pw["p_below_bonf"], f"{key}: pairs significant after Bonferroni", ev)
    claim(f"{k}_pw_min", pw["min_test"], f"{key}: lowest test accuracy", ev, "{:.4f}")
    claim(f"{k}_pw_max", pw["max_test"], f"{key}: highest test accuracy", ev, "{:.4f}")
    claim(f"{k}_pw_sd", pw["sd_test"], f"{key}: SD of test accuracy across runs", ev, "{:.4f}")
    claim(f"{k}_pw_se", pw["se_test"], f"{key}: binomial SE of one test accuracy", ev, "{:.4f}")
for task, k in (("coupon", "c"), ("headlines", "h")):
    rows = REFLECT["ablations"][task]
    rules = [r for r in rows if r["kind"] == "rules"]
    rand = [r for r in rows if r["kind"] == "random"]
    ev = "outputs/ablations (no LLM), docs/paper/ablations.py"
    if rules:
        claim(f"{k}_rules", rules[0]["test"], f"{task}: rule-based portfolio, test accuracy", ev, "{:.4f}")
        claim(f"{k}_rules_p", rules[0]["p_vs_final"], f"{task}: McNemar p, submitted vs rules", ev, "{:.3f}")
        claim(f"{k}_rules_n", rules[0]["experiments"], f"{task}: experiments of the rule-based run", ev)
    if rand:
        tests = [r["test"] for r in rand]
        claim(f"{k}_rand_n", len(rand), f"{task}: random-search runs", ev)
        claim(f"{k}_rand_mean", sum(tests) / len(tests), f"{task}: mean test accuracy of random search", ev, "{:.4f}")
        claim(f"{k}_rand_min", min(tests), f"{task}: lowest random-search test accuracy", ev, "{:.4f}")
        claim(f"{k}_rand_max", max(tests), f"{task}: highest random-search test accuracy", ev, "{:.4f}")
        claim(f"{k}_rand_sig", sum(r["p_vs_final"] < 0.05 for r in rand), f"{task}: random runs differing from submitted at p<0.05", ev)
claim("c_budget_used", RUNS[FINAL["coupon"]]["cost"] / 20 * 100, "coupon: share of the 20 RMB budget used (%)", "computed", "{:.0f}")
claim("h_budget_used", RUNS[FINAL["headlines"]]["cost"] / 20 * 100, "headlines: share of the budget used (%)", "computed", "{:.0f}")

# ------------------------------------------------------------------ write
claim("n_claims", len(CLAIMS) + 1, "assertions in this registry", "assertions.py")
(HERE / "claims.json").write_text(json.dumps(CLAIMS, indent=1, ensure_ascii=False), encoding="utf-8")
tex = ["% generated by assertions.py; do not edit", r"\makeatletter"]
tex += [r"\expandafter\def\csname claim@%s\endcsname{%s}" % (k, v["shown"].replace("%", r"\%")) for k, v in CLAIMS.items()]
tex += [r"\newcommand{\claim}[1]{\ifcsname claim@#1\endcsname\csname claim@#1\endcsname\else\errmessage{unknown claim #1}\fi}",
        r"\makeatother"]
(HERE / "claims.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")
for k, v in CLAIMS.items():
    print(f"{k:16} {v['shown']:>10}  {v['statement']}")
