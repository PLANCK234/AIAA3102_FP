"""Build report.pdf: an illustrated report whose numbers and quotes come from the run logs.

    python docs/report/extract_data.py      # outputs/ -> data/runs.json
    python docs/report/paired_tests.py      # paired tests -> data/paired.json
    python docs/report/build_story.py       # HTML + SVG -> report.pdf (needs Chrome or Edge)

Every quotation is checked word for word against the logs; the build fails on a mismatch.
"""

from __future__ import annotations

import html
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = json.loads((HERE / "data/runs.json").read_text(encoding="utf-8"))
PAIRED = {r["run"]: r for r in json.loads((HERE / "data/paired.json").read_text(encoding="utf-8"))}
RUNS = {r["run"]: r for r in DATA["runs"]}
COUPON, HEAD = "20261121-120449-coupon-222314", "20261121-120449-headlines-2caf95"
V1_HEAD, V1_COUPON = "20261116-091200-headlines-ec4b1a", "20261116-091200-coupon-2a98a5"
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]

INK, SOFT, MUTE, GRID, PAPER = "#14212b", "#47545f", "#7b8791", "#dfe4e8", "#fcfcfb"
BLUE, ORANGE, NIGHT, RED = "#2a78d6", "#eb6834", "#0c1d29", "#c8372d"
TASK = {"coupon": BLUE, "headlines": ORANGE}

VERSION = {  # run prefix -> (version, what the version was)
    "20261116-080934": "early", "20261116-081213": "early", "20261116-081641": "early", "20261116-083925": "early",
    "20261116-091200": "v1", "20261116-112321": "v2", "20261116-122007": "v2", "20261116-123024": "v2",
    "20261116-144759": "v3", "20261116-144801": "v3", "20261116-231837": "v4", "20261116-231839": "v4",
    "20261118-171003": "v4b", "20261118-171005": "v4b", "20261120-061907": "v5", "20261120-061908": "v5",
    "20261121-050450": "v6", "20261121-073934": "v6", "20261121-101158": "v7", "20261121-120449": "v8",
}
NOTES = {
    "20261116-080934": "aborted: price file update", "20261116-081213": "LLM call failed; its unknown usage is not in the 0.08",
    "20261116-112321": "aborted: output truncation fix", "20261116-122007": "aborted: console encoding crash",
    "20261116-144759": "budget ran out before wrap-up",
    "20261118-171005": "bug: transformer runs failed on fp16 overflow",
    "20261120-061907": "cut short by 3 read timeouts", "20261121-050450": "aborted: launching session ended",
}


def version(run):
    return VERSION[run[:15]]


# --------------------------------------------------------------------------- quotes
def reasons(run):
    events = [json.loads(x) for x in (ROOT / "outputs" / run / "events.jsonl").open(encoding="utf-8")]
    return [e["decision"].get("reason") or "" for e in events if e["event"] == "agent_decision"]


LOG = {COUPON: reasons(COUPON), HEAD: reasons(HEAD)}


def quote(run, step, text):
    """A quotation from the reason of decision `step` (1-based); fails the build if it is not verbatim."""
    if text not in LOG[run][step - 1]:
        sys.exit(f"quote not found in {run} decision {step}: {text!r}")
    return f"“{html.escape(text)}”"


# --------------------------------------------------------------------------- svg helpers
def T(x, y, s, size=11, fill=SOFT, anchor="start", weight=400, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" {extra}>{html.escape(s)}</text>')


def L(x1, y1, x2, y2, stroke=GRID, w=1.0, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w}" {extra}/>'


def DOT(x, y, r=5, fill=BLUE, stroke=PAPER, w=2, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>'


def svg(w, h, body, label):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}" '
            f'style="width:100%;height:auto;display:block"><defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" '
            f'markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="{SOFT}"/></marker></defs>'
            + "".join(body) + "</svg>")


def figure(drawing, caption):
    return f"<figure>{drawing}<figcaption>{caption}</figcaption></figure>"


# --------------------------------------------------------------------------- cover
def cover_art():
    W, H, body = 794, 560, []
    total = sum(len(r["experiments"]) for r in DATA["runs"])
    x0, x1, y_of = 46, W - 46, lambda a: 520 - (a - 0.48) / (0.82 - 0.48) * 470
    i = 0
    for r in DATA["runs"]:
        pts = []
        final = r["run"] in (COUPON, HEAD)
        color = "#5aa2f0" if r["task"] == "coupon" else "#ff8a5c"
        for e in r["experiments"]:
            x = x0 + (x1 - x0) * i / (total - 1)
            i += 1
            if e["acc"]:
                pts.append((x, y_of(e["acc"])))
        if len(pts) > 1:
            d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
            body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{1.8 if final else 0.8}" '
                        f'opacity="{0.95 if final else 0.35}"/>')
        for x, y in pts:
            if final:
                body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{color}" opacity="0.16"/>')
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.6 if final else 2.1}" fill="{color}" '
                        f'opacity="{1 if final else 0.75}"/>')
    for a in (0.5, 0.6, 0.7, 0.8):
        body.insert(0, L(x0, y_of(a), x1, y_of(a), "#24404f", 0.7))
        body.insert(0, T(x0, y_of(a) - 4, f"{a:.1f}", 9.5, "#7f99a8"))
    body.append(T(x1, y_of(0.5) + 17, "a coin flip", 9.5, "#7f99a8", "end"))
    return svg(W, H, body, "Validation accuracy of every experiment in every formal run"), total


# --------------------------------------------------------------------------- charts
def axis_y(lo, hi, step, y_of, x0, x1, fmt="{:.2f}"):
    out, v = [], lo
    while v <= hi + 1e-9:
        out += [L(x0, y_of(v), x1, y_of(v)), T(x0 - 8, y_of(v) + 4, fmt.format(v), 10.5, MUTE, "end")]
        v += step
    return out


def v1_chart():
    r = RUNS[V1_HEAD]
    W, H, x0, x1 = 700, 285, 46, 686
    y = lambda a: 238 - (a - 0.64) / (0.82 - 0.64) * 212
    x = lambda i: x0 + 14 + (x1 - x0 - 28) * (i - 1) / (len(r["experiments"]) - 1)
    b = axis_y(0.65, 0.80, 0.05, y, x0, x1)
    best, pts = 0, []
    for e in r["experiments"]:
        best = max(best, e["acc"])
        pts.append((x(e["id"]), y(best)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(
        f" H{px:.1f} V{py:.1f}" for px, py in pts[1:])
    b.append(f'<path d="{d}" fill="none" stroke="{ORANGE}" stroke-width="2"/>')
    for e in r["experiments"]:
        a = e["acc"]
        if a < 0.64:
            b += [f'<path d="M{x(e["id"]) - 4:.1f} 240 h8 l-4 7z" fill="{RED}"/>',
                  T(x(e["id"]), 259, f"{a:.2f}", 9.5, RED, "middle")]
        elif e["algorithm"] == "soft_voting_ensemble":
            b.append(f'<rect x="{x(e["id"]) - 4:.1f}" y="{y(a) - 4:.1f}" width="8" height="8" rx="1.5" fill="{INK}" '
                     f'stroke="{PAPER}" stroke-width="1.5"/>')
        elif e["seed"] != 42:
            b.append(DOT(x(e["id"]), y(a), 4.2, PAPER, ORANGE, 2))
        else:
            b.append(DOT(x(e["id"]), y(a), 4.2, "#b9c1c8"))
    b += [L(x0, y(r["test"]), x1, y(r["test"]), INK, 1.2, 'stroke-dasharray="5 4"'),
          T(x0 + 6, y(r["test"]) - 6, f"test score of the delivered model: {r['test']:.4f}", 10.5, INK, weight=600),
          T(x1 - 4, y(r["val"]) - 9, f"validation {r['val']:.4f}", 10.5, INK, "end", 600),
          T((x0 + x1) / 2, 280, "experiment number (1 to 41)", 10.5, MUTE, "middle")]
    lx = x0 + 4
    for mark, label in (("g", "default seed 42"), ("o", "different seed"), ("s", "ensemble"), ("l", "best so far")):
        b.append({"g": DOT(lx + 5, 13, 4.2, "#b9c1c8"), "o": DOT(lx + 5, 13, 4.2, PAPER, ORANGE, 2),
                  "s": f'<rect x="{lx + 1}" y="9" width="8" height="8" rx="1.5" fill="{INK}"/>',
                  "l": L(lx - 2, 13, lx + 12, 13, ORANGE, 2)}[mark])
        b.append(T(lx + 17, 17, label, 10.5))
        lx += 34 + len(label) * 6.1
    return svg(W, H, b, "The 41 experiments of the first headline run")


def run_chart(run, lo, hi, step, rows, notes, height=300):
    """Trajectory of a final run. notes: {experiment: (label, dx, dy, anchor)}"""
    r = RUNS[run]
    col = TASK[r["task"]]
    W, H, x0, x1 = 700, height, 46, 686
    top, bot = 34, height - 50
    y = lambda a: bot - (a - lo) / (hi - lo) * (bot - top)
    n = len(r["experiments"])
    x = lambda i: x0 + 26 + (x1 - x0 - 52) * (i - 1) / (n - 1)
    best = max(e["acc"] for e in r["experiments"])
    se = math.sqrt(best * (1 - best) / rows)
    b = [f'<rect x="{x0}" y="{y(best):.1f}" width="{x1 - x0}" height="{y(best - se) - y(best):.1f}" fill="{col}" opacity="0.10"/>']
    b += axis_y(lo, hi, step, y, x0, x1)
    b += [f'<rect x="{x1 - 236}" y="5" width="14" height="10" rx="2" fill="{col}" opacity="0.18"/>',
          T(x1 - 2, 14, f"within one standard error ({se:.4f}) of the best", 10.2, MUTE, "end")]
    ok = [(x(e["id"]), y(e["acc"])) for e in r["experiments"] if e["acc"] >= lo]
    b.append('<path d="M' + " L".join(f"{a:.1f} {c:.1f}" for a, c in ok) + f'" fill="none" stroke="{col}" stroke-width="1.4" opacity="0.45"/>')
    for e in r["experiments"]:
        i, a = e["id"], e["acc"]
        b.append(T(x(i), bot + 20, str(i), 10.5, MUTE, "middle"))
        if a < lo:
            b += [f'<path d="M{x(i) - 5:.1f} {bot - 9} h10 l-5 8z" fill="{RED}"/>',
                  T(x(i), bot - 14, f"{a:.3f}", 10.5, RED, "middle", 600)]
            py = bot - 14
        else:
            if i == r["selected"]:
                b.append(DOT(x(i), y(a), 10.5, "none", INK, 1.8))
            b.append(DOT(x(i), y(a), 6, col))
            py = y(a)
        if i in notes:
            s, dx, dy, anchor = notes[i]
            b.append(T(x(i) + dx, py + dy, s, 10.5, INK, anchor, 600))
    b += [T((x0 + x1) / 2, height - 8, "experiment", 10.5, MUTE, "middle"),
          T(x0 - 36, 14, "validation accuracy", 10.5, MUTE)]
    return svg(W, H, b, f"Validation accuracy of every experiment in {run}")


def scoreboard(task):
    runs = [r for r in DATA["runs"] if r["task"] == task and r["test"] is not None]
    col = TASK[task]
    W, x0, x1, rowh = 340, 62, 326, 21
    H = 34 + rowh * len(runs) + 30
    lo, hi = (0.745, 0.80) if task == "coupon" else (0.69, 0.80)
    x = lambda a: x0 + (a - lo) / (hi - lo) * (x1 - x0)
    b, v = [], lo
    ticks = (0.75, 0.76, 0.77, 0.78, 0.79, 0.80) if task == "coupon" else (0.70, 0.72, 0.74, 0.76, 0.78, 0.80)
    for v in ticks:
        b += [L(x(v), 24, x(v), H - 26), T(x(v), H - 10, f"{v:.2f}", 10, MUTE, "middle")]
    for k, r in enumerate(runs):
        yy = 36 + rowh * k
        final = r["run"] in (COUPON, HEAD)
        if final:
            b.append(f'<rect x="4" y="{yy - 10}" width="{W - 8}" height="20" rx="4" fill="{col}" opacity="0.12"/>')
        b.append(T(8, yy + 4, version(r["run"]), 10.5, INK, weight=700 if final else 400))
        b.append(L(x(r["test"] - r["se_test"]), yy, x(r["test"] + r["se_test"]), yy, col, 1.4))
        b.append(L(x(r["val"]), yy, x(r["test"]), yy, "#b3bcc4", 1.2, 'stroke-dasharray="2 2"'))
        b.append(DOT(x(r["val"]), yy, 3.8, PAPER, MUTE, 1.5))
        b.append(DOT(x(r["test"]), yy, 5, col))
    name = "Coupon" if task == "coupon" else "Headlines"
    b.append(T(8, 14, name, 12, INK, weight=700))
    return svg(W, H, b, f"Validation and test accuracy of every completed {name} run")


def cost_chart():
    runs = DATA["runs"]
    W, H, x0, x1, bot = 700, 250, 36, 690, 196
    y = lambda v: bot - v / 20 * 166
    b = [L(x0, y(v), x1, y(v)) + T(x0 - 6, y(v) + 4, str(v), 10.5, MUTE, "end") for v in (0, 5, 10, 15)]
    b += [L(x0, y(20), x1, y(20), RED, 1.4, 'stroke-dasharray="5 4"'),
          T(x1, y(20) - 6, "course cap: 20 RMB per task", 10.5, RED, "end", 600)]
    bw = (x1 - x0) / len(runs)
    last = None
    for i, r in enumerate(runs):
        h = max(1.5, y(0) - y(r["cost"]))
        col = TASK[r["task"]]
        done = r["test"] is not None
        xx = x0 + bw * i + 3
        fill = f'fill="{col}"' if done else f'fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-width="1"'
        b.append(f'<path d="M{xx:.1f} {bot} v{-h + 3:.1f} q0 -3 3 -3 h{bw - 12:.1f} q3 0 3 3 v{h - 3:.1f} z" {fill}/>')
        if r["run"] in (COUPON, HEAD):
            b.append(T(xx + (bw - 6) / 2, y(r["cost"]) - 6, f"{r['cost']:.2f}", 10.5, INK, "middle", 700))
        v = version(r["run"])
        if v != last:
            b.append(T(xx, bot + 17, v, 10.5, INK))
            last = v
    lx = x0
    for c, o, s in ((BLUE, 1, "coupon"), (ORANGE, 1, "headlines"), (MUTE, 0.2, "outlined: aborted run")):
        b += [f'<rect x="{lx}" y="226" width="10" height="10" rx="2" fill="{c}" fill-opacity="{o}" stroke="{c}"/>', T(lx + 16, 235, s, 10.5)]
        lx += 110
    return svg(W, H, b, "LLM cost of every formal run in RMB")


def box(x, y, w, h, title, lines, stroke=SOFT, fill=PAPER, ts=12.5):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
           T(x + 12, y + 21, title, ts, INK, weight=700)]
    return out + [T(x + 12, y + 39 + 15 * i, s, 10.6, SOFT) for i, s in enumerate(lines)]


def arrow(x1, y1, x2, y2, label="", lx=0, ly=-6, anchor="middle", stroke=SOFT, dash=""):
    out = [L(x1, y1, x2, y2, stroke, 1.5, f'marker-end="url(#a)" {dash}')]
    return out + ([T((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, 10.2, SOFT, anchor, 400, 'font-style="italic"')] if label else [])


def architecture():
    b = box(6, 14, 152, 92, "Task file", ["modality, type, metric", "paths to the splits", "no name, no description"])
    b += box(6, 150, 152, 78, "Train + validation", ["all profiling, tuning,", "and model selection"], BLUE, "#eff5fc")
    b += box(6, 272, 152, 78, "Test split (locked)", ["opened once, after the", "model is fixed"], RED, "#fcf0ee")
    b += box(252, 14, 190, 120, "Agent (agent/)", ["research review", "fact check, code check", "one decision, as JSON", "controller with hard rules", "never trains, never sees files"], ORANGE, "#fdf3ee")
    b += box(252, 190, 190, 160, "Runner (runtime/)", ["only module that knows both", "sides; runs the loop", "picks the final model", "refits tabular models", "opens the test split once", "writes every event to disk", "enforces time and caps"], INK, "#f1f4f6")
    b += box(530, 14, 164, 120, "Metered LLM client", ["DeepSeek-V4-Pro", "reserve worst case first", "book real token counts", "unknown usage: book", "the worst case"], ORANGE, "#fdf3ee")
    b += box(530, 190, 164, 160, "ML engine (tools/, models/)", ["profile, catalog", "train, Optuna search", "diagnostics", "feature-code sandbox", "save, reload, predict", "", "never calls an LLM"], BLUE, "#eff5fc", 11.2)
    b += arrow(158, 60, 246, 205, "declares", -24, -2)
    b += arrow(158, 189, 246, 236, "loads", 0, 17)
    b += arrow(158, 311, 246, 320, "once, at the end", 0, 22, stroke=RED, dash='stroke-dasharray="5 4"')
    b += arrow(322, 190, 322, 141, "state", -8, 4, "end")
    b += arrow(374, 134, 374, 183, "one experiment", 8, 4, "start")
    b += arrow(442, 58, 524, 58, "prompt")
    b += arrow(530, 96, 448, 96, "reply, tokens", 0, 16)
    b += arrow(442, 244, 524, 244, "run it")
    b += arrow(530, 300, 448, 300, "scores, diagnosis", 0, 16)
    return svg(700, 362, b, "Architecture: the agent decides, the engine executes, the runner connects them")


def loop():
    names = [("1  Review", ["read all evidence,", "name the bottleneck,", "propose up to 3 ideas"]),
             ("2  Verify", ["check quoted numbers,", "sandbox the feature", "code the LLM wrote"]),
             ("3  Decide", ["one experiment, or", "stop; invalid JSON is", "returned with the error"]),
             ("4  Run", ["train, tune on train", "folds, score on", "validation"]),
             ("5  Diagnose", ["overfit gap, weak", "slices, collapse,", "value of averaging"])]
    b = []
    for i, (t, ls) in enumerate(names):
        x = 4 + i * 141
        b += box(x, 22, 126, 92, t, ls, ORANGE if i in (0, 2) else INK if i == 1 else BLUE,
                 "#fdf3ee" if i in (0, 2) else "#f1f4f6" if i == 1 else "#eff5fc")
        if i < 4:
            b += arrow(x + 126, 68, x + 139, 68)
    b += [f'<path d="M631 114 V146 H67 V120" fill="none" stroke="{SOFT}" stroke-width="1.5" marker-end="url(#a)"/>',
          T(350, 163, "results, diagnosis and research notes return to the next review (up to 12 experiments)", 10.8, SOFT, "middle", 400, 'font-style="italic"')]
    return svg(700, 172, b, "The decision loop in five steps")


REPLAY = [  # run, step, recorded mistake, first completed replay, last replay
    ("coupon v3, step 13", "4th try in one category", "stop", "", "good"),
    ("headlines v3, step 5", "seed re-run, collapse", "lower learning rate", "", "good"),
    ("headlines v3, step 8", "seed re-run", "seed re-run again", "max_length 256", "noop"),
    ("headlines v3, step 11", "seed re-run", "seed re-run again", "new model", "good"),
    ("headlines v3, step 13", "seed re-run", "not run (budget)", "max_length 256", "noop"),
    ("headlines v3, step 14", "seed re-run", "not run (budget)", "new model", "good"),
    ("headlines v4, step 7", "pointless max_length", "not run (budget)", "stop", "good"),
    ("headlines early, step 6", "4th try in one category", "not run (budget)", "roberta, lower rate", "rule"),
    ("coupon early, step 8", "4th try in one category", "not run (budget)", "switch to boosting", "good"),
]


def replay_table():
    tag = {"good": ("ok", "fixed"), "noop": ("bad", "no effect"), "rule": ("mid", "judgement call")}
    rows = "".join(
        f"<tr><td>{a}</td><td>{m}</td><td>{f}</td><td>{l or '&nbsp;'}</td><td><span class='tag {tag[s][0]}'>{tag[s][1]}</span></td></tr>"
        for a, m, f, l, s in REPLAY)
    return ("<table class='t rp'><tr><th>Recorded decision</th><th>Mistake in the log</th><th>Replay 1 (4 of 9)</th>"
            f"<th>Replay 2 (7 of 7)</th><th>Our reading</th></tr>{rows}</table>")


# --------------------------------------------------------------------------- pages
CSS = """
@page{size:A4;margin:0}*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:10.2pt/1.52 'Segoe UI','Microsoft YaHei',sans-serif;color:#14212b;background:#fff}
.page{width:210mm;height:297mm;padding:17mm 18mm 16mm;position:relative;overflow:hidden;break-after:page;background:#fff}
.page:last-child{break-after:auto}
h1{font:700 25pt/1.13 Georgia,serif;margin:0 0 3mm;letter-spacing:-.2pt}h2{font:700 13pt/1.25 Georgia,serif;margin:5mm 0 1.6mm}
p{margin:0 0 2.6mm}.lead{font:12.2pt/1.5 Georgia,serif;color:#33424d;margin-bottom:4mm}
.k{font-weight:600;font-size:9pt;color:#eb6834;margin-bottom:1.5mm}
.foot{position:absolute;left:18mm;right:18mm;bottom:8mm;font-size:8pt;color:#7b8791;display:flex;justify-content:space-between}
figure{margin:3mm 0 4mm}figcaption{font-size:8.8pt;line-height:1.42;color:#47545f;margin-top:1.6mm}
ul{margin:0 0 2.5mm;padding-left:5mm}li{margin-bottom:1.3mm}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:6mm}.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:5mm}.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm}
.tile{background:#f3f6f8;border-radius:3mm;padding:4mm 4.2mm}.tile b{display:block;font:700 12pt/1.25 Cambria,serif;margin-bottom:1mm}.tile p{font-size:9.3pt;line-height:1.42;margin:0}
.num{font:700 27pt/1.05 Cambria,serif;margin-bottom:1mm}.cap{font-size:9pt;line-height:1.35;color:#47545f}
.q{font:italic 11.2pt/1.46 Georgia,serif;background:#f3f6f8;border-radius:3mm;padding:3.6mm 4.6mm;margin:0 0 3mm}.q small{display:block;font:600 8.6pt 'Segoe UI';color:#7b8791;margin-top:1.2mm}
table.t{border-collapse:collapse;width:100%;font-size:8.8pt;line-height:1.36;margin:1mm 0 3mm}.t th{text-align:left;font-weight:600;border-bottom:1.2pt solid #14212b;padding:1.1mm 1.6mm}.t td{border-bottom:.5pt solid #dfe4e8;padding:1.05mm 1.6mm;vertical-align:top}
.ap td:nth-child(-n+9),.ap th{white-space:nowrap}.rp td{white-space:nowrap;padding-top:.6mm!important;padding-bottom:.6mm!important;font-size:8.3pt}.t .r{text-align:right;font-variant-numeric:tabular-nums}.t tr.hi td{background:#fdf3ee;font-weight:600}
.tag{font-size:8pt;font-weight:600;padding:.2mm 1.8mm;border-radius:2mm;white-space:nowrap}.ok{background:#dff3e8;color:#0d5f35}.bad{background:#fbe3e0;color:#97241c}.mid{background:#fdf0d2;color:#714c00}
code{font:8.9pt Consolas,monospace;background:#f3f6f8;padding:0 .8mm;border-radius:1mm}
.cover{background:#0c1d29;color:#fff;padding:24mm 0 0}.cover .in{padding:0 22mm}.cover h1{font-size:50pt;line-height:1;margin:0 0 5mm}.cover .s{font:16pt/1.4 Georgia,serif;color:#c9d8e1;max-width:140mm}
.cover .art{margin-top:9mm}.cover .n{font-size:13pt;line-height:1.7}.cover .m{color:#9fb4c1;font-size:9.6pt;line-height:1.55;margin-top:2mm}
.cover .legend{font-size:9pt;color:#9fb4c1;padding:2mm 22mm 6mm}.sw{display:inline-block;width:2.6mm;height:2.6mm;border-radius:50%;margin:0 1.4mm 0 0}
.sm{font-size:9pt;line-height:1.43;color:#47545f}
"""


CHARTS = {}


def export_figures(figures):
    """Write each figure as SVG and 3x PNG to figures/ (reused by the slides and the video)."""
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    for name, (drawing, background) in figures.items():
        w, hgt = (int(v) for v in drawing.split('viewBox="0 0 ')[1].split('"')[0].split())
        drawing = drawing.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        (out / f"{name}.svg").write_text(drawing, encoding="utf-8")
        tmp = out / "_tmp.html"
        tmp.write_text(f"<meta charset=utf-8><style>html,body{{margin:0;background:{background};font-family:'Segoe UI'}}"
                       f"svg{{width:{w}px!important}}</style>{drawing}", encoding="utf-8")
        subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=3",
                        f"--window-size={w},{hgt}", f"--screenshot={out / (name + '.png')}", tmp.as_uri()],
                       check=True, capture_output=True, timeout=120)
        tmp.unlink()


def page(n, chapter, body):
    return (f"<section class='page'>{f'<div class=k>{chapter}</div>' if chapter else ''}{body}"
            f"<div class='foot'><span>Learning to Doubt · AIAA 3102 final project report</span><span>{n}</span></div></section>")


def build():
    c, h, v1h, v1c = RUNS[COUPON], RUNS[HEAD], RUNS[V1_HEAD], RUNS[V1_COUPON]
    ph, pc = PAIRED[V1_HEAD], PAIRED[V1_COUPON]
    total = sum(r["cost"] for r in DATA["runs"])
    rep = sum(DATA["replays"].values())
    completed = [r for r in DATA["runs"] if r["test"] is not None]
    others = [PAIRED[r["run"]] for r in completed if r["run"] in PAIRED]
    worse = [r for r in others if r["diff"] > 0 and r["p"] < 0.05]
    better = [r for r in others if r["diff"] < 0 and r["p"] < 0.05]
    seeds = sum(e["seed"] != 42 for e in v1h["experiments"])
    art, n_exp = cover_art()
    assert all(e["seed"] == 42 for r in (c, h) for e in r["experiments"])
    assert c["unresolved"] == h["unresolved"] == 0 and c["fallback"] == h["fallback"] == 0
    P = []

    P.append(f"""<section class="page cover"><div class="in"><h1>Learning<br>to Doubt</h1>
<div class="s">How a general classification SuperAgent chased noise, read its own logs, and learned when to stop</div></div>
<div class="art">{art}</div>
<div class="legend"><span class="sw" style="background:#5aa2f0"></span>coupon task &nbsp;&nbsp;<span class="sw" style="background:#ff8a5c"></span>headline task
&nbsp;&nbsp; Each dot is one of the {n_exp} experiments in our {len(DATA['runs'])} formal-mode runs, in time order. Height is validation accuracy; a thread is one run. The two bright threads are the submitted runs.</div>
<div class="in"><div class="n">唐国富 Guofu TANG &nbsp;·&nbsp; 陈泳如 Yongru CHEN &nbsp;·&nbsp; 侯伯咏</div>
<div class="m">AIAA 3102 Final Project Report · November 2026<br>Submitted SuperAgent: git commit da000c6</div></div></section>""")

    P.append(page(2, "", f"""<h1>The short version</h1>
<p class="lead">We built one agent that receives an unfamiliar classification task and delivers a model with nobody steering. It reads the data, argues with itself, runs experiments, and decides when it has had enough.</p>
<div class="g4">
<div class="tile"><div class="num" style="color:{BLUE}">{c['test']:.4f}</div><div class="cap">test accuracy, coupon acceptance (tabular)</div></div>
<div class="tile"><div class="num" style="color:{ORANGE}">{h['test']:.4f}</div><div class="cap">test accuracy, headline comparison (text pairs)</div></div>
<div class="tile"><div class="num">{c['cost']:.2f}<span style="font-size:14pt"> / </span>{h['cost']:.2f}</div><div class="cap">RMB of LLM usage per task, against a cap of 20</div></div>
<div class="tile"><div class="num">0</div><div class="cap">human interventions, seed re-runs, and calls with unknown usage in the two submitted runs</div></div></div>
<h2>What we found</h2>
<div class="g2"><div><p><b>The first agent could not stop.</b> Given 50 experiments, it spent {seeds} of {len(v1h['experiments'])} headline experiments on changed random seeds and treated the wobble as progress.</p>
<p><b>Its logs were the best teacher.</b> Every prompt, score, token and decision is recorded. Reading them told us more than any accuracy table, and let us replay single decisions for about half an RMB.</p></div>
<div><p><b>Doubt made the agent disciplined.</b> It now checks its own evidence, compares gains with measurement noise, and stopped the coupon run three experiments early.</p>
<p><b>Doubt did not raise the score.</b> Our first version still has the higher test accuracy on both tasks. Chapter 6 says by how much and how sure we are.</p></div></div>
<h2>Where the required content is</h2>
<table class="t"><tr><th>Course requirement</th><th>Chapter</th><th>Page</th></tr>
<tr><td>Task, rules and constraints</td><td>1. The brief</td><td>3</td></tr>
<tr><td>System design and generality</td><td>2. The machine</td><td>4, 5</td></tr>
<tr><td>Main experiments and autonomous improvement</td><td>3. The agent that could not stop · 4. Teaching it to doubt · 5. The submitted runs</td><td>6 to 9</td></tr>
<tr><td>Results and resource usage</td><td>6. The scoreboard · 7. The bill, and other tasks</td><td>10, 11</td></tr>
<tr><td>Limitations</td><td>8. What we would not claim</td><td>12</td></tr>
<tr><td>Reproducibility, AI tool usage statement</td><td>9. Check our work</td><td>13</td></tr>
<tr><td>All formal runs, including failures</td><td>Appendix</td><td>14</td></tr></table>
<p class="sm">Validation accuracy is what the agent sees while it works. Test accuracy is measured once per run, after the model is fixed. A standard error (SE) is the typical size of a chance fluctuation in a score; on our test sets it is about 0.008.</p>"""))

    P.append(page(3, "Chapter 1", """<h1>The brief</h1>
<p class="lead">Imagine handing a stranger a folder of data and one line: “classify this, the metric is accuracy.” Then leaving the room.</p>
<p>The SuperAgent has to analyse the data, choose methods, run experiments, learn from the results and hand back a working model. Four rules from the course shaped everything that follows.</p>
<div class="g2">
<div class="tile"><b>One agent, any task</b><p>Tabular, text or image; two classes or many. No branch may depend on a task or dataset name. The free-text description in our task files is dropped on load, so the agent never reads it.</p></div>
<div class="tile"><b>Nobody at the wheel</b><p>During a run, no person edits code, suggests the next experiment or picks the model. Every formal result here comes from a complete autonomous run.</p></div>
<div class="tile"><b>The test set opens once</b><p>Training, tuning and model selection use the train and validation splits. The runner opens the test split only after the model is fixed.</p></div>
<div class="tile"><b>Twenty RMB per task</b><p>Only Qwen or DeepSeek models released by 2026-10-21, billed at official standard prices without discounts. Every call and token is logged.</p></div></div>
<h2>The two released tasks</h2>
<table class="t"><tr><th>Task</th><th>Input</th><th class="r">Train</th><th class="r">Validation</th><th class="r">Test</th><th>Question</th></tr>
<tr><td><b>Coupon</b></td><td>21 categorical columns about a driver and a trip</td><td class="r">8,117</td><td class="r">2,030</td><td class="r">2,537</td><td>Will the driver accept the coupon?</td></tr>
<tr><td><b>Headlines</b></td><td>Two headlines for the same story</td><td class="r">8,301</td><td class="r">940</td><td class="r">3,232</td><td>Which one was clicked more often?</td></tr></table>
<p>Both are binary and scored by accuracy. Both are hard for a reason: much of what decides the answer is not in the data. Two headlines can tell the same story, and only one gets the click:</p>
<div class="q">“Nearly 75% of our crops have vanished in the last 100 years. Where the heck did they go?”<br>or “100 years ago, people were eating things that most of us will never taste.”<small>One training pair. The second headline won.</small></div>
<p>The validation sets are small. With 940 headline pairs, a score of 0.77 carries a standard error of about 0.014, so two models 0.01 apart may be equally good. That single fact drives the whole story: <b>an agent that compares many scores on a small validation set will find winners that are not there.</b></p>"""))

    P.append(page(4, "Chapter 2", f"""<h1>The machine</h1>
<p class="lead">One part thinks, one part works, and a third keeps them apart.</p>
{figure(architecture(), "<b>Figure 1. Who talks to whom.</b> The agent and the ML engine never import each other. The runner passes state one way and one experiment the other. Task and dataset identity never reach the agent, and the test split is reachable only from the runner's last step.")}
<div class="g2"><div><h2>Why the wall matters</h2><p>The engine can be tested without an LLM, and the agent cannot touch files, train silently or peek at the test split. A new algorithm is added by registering its parameter ranges in the catalog; the agent code does not change.</p>
<p>The same loop handles CSV, TSV, NPY arrays and image folders. If no validation file is given, a fixed stratified split is made.</p></div>
<div><h2>Choosing the final model</h2><p>The highest validation score wins. If that is an ensemble and a single model is within one standard error, the single model is delivered.</p><p>Tabular models are refitted on train plus validation. Deep models keep the weights that were validated, because a blind refit can collapse without warning.</p></div></div>
<table class="t"><tr><th>Modality</th><th>Algorithms in the catalog</th><th>Notes</th></tr>
<tr><td>Tabular</td><td>gradient boosting, random forest, extra trees</td><td>Optuna search inside one experiment, cross-validated on training rows only</td></tr>
<tr><td>Text</td><td>fine-tuned distilroberta, roberta-base, multilingual BERT</td><td>one or two text columns; optional training on both orders of a pair (“pair-swap”)</td></tr>
<tr><td>Image</td><td>pretrained ResNet-18 or ResNet-50</td><td>optional frozen backbone; augmentation chosen by the agent</td></tr>
<tr><td>Any</td><td>soft-voting ensemble</td><td>averages saved validation probabilities of 2 to 5 experiments</td></tr></table>"""))

    P.append(page(5, "Chapter 2, continued", f"""<h1>Anatomy of a decision</h1>
<p class="lead">Before each experiment, the agent must explain itself, and the explanation is checked.</p>
{figure(loop(), "<b>Figure 2. The decision loop.</b> Orange steps are LLM calls, the grey step is a mechanical check, blue steps run in the ML engine. A decision normally takes two calls.")}
<div class="g3">
<div class="tile"><b>Claims are verified</b><p>Each claim in a review cites an experiment or the data profile. The runner checks that the experiment exists and the quoted number appears there. Unverified claims are marked and may not be used.</p></div>
<div class="tile"><b>Code is sandboxed</b><p>The LLM may write a feature function. It passes a static check, runs in a separate process with a time limit, and must give the same answer on half the rows as on all of them, which blocks leaks between rows.</p></div>
<div class="tile"><b>Money is reserved</b><p>Before a call is sent, its worst possible cost must fit the remaining budget. Afterwards the provider's token counts are booked. A call with unknown usage is booked at its worst case.</p></div></div>
<h2>Built-in scepticism</h2>
<ul><li>Differences below one validation standard error count as noise.</li>
<li>A finished configuration is not re-run with a new seed.</li>
<li>After three experiments of the same kind without a gain, the next must change kind: data, model or training.</li>
<li>After a training collapse, lower the learning rate instead of trying again.</li></ul>
<h2>What the agent sees after each experiment</h2>
<p>The train-to-validation gap, recall per class, the confusion matrix, the weakest slices and the most confident mistakes. For trees it adds permutation importance and search results; for deep models, loss and predictions per epoch, so a collapse is visible. It is also told what averaging with the current best model would score.</p>
<h2>When the LLM misbehaves</h2>
<p>Unknown algorithms, out-of-range parameters, duplicates and unsafe code are rejected with the reason, and the model may try again. If replies stay invalid, a rule-based planner takes that one step. Neither submitted run needed it. The controller stops at 12 experiments, 240 minutes or the budget limit, and refuses to stop before at least one experiment has succeeded.</p>"""))

    P.append(page(6, "Chapter 3", f"""<h1>The agent that could not stop</h1>
<p class="lead">Our first full version was allowed 50 experiments. On the headline task it used 41, stopped only because four hours had passed, and delivered its best-looking score last.</p>
{figure(v1_chart(), f"<b>Figure 3. Version 1 on the headline task.</b> The line of best results climbs for four hours. Hollow dots are experiments with a changed seed ({seeds} of {len(v1h['experiments'])}); squares are ensembles of earlier runs. The delivered ensemble scored {v1h['val']:.4f} on validation and {v1h['test']:.4f} on test. Red marks are runs below the axis.")}
<p>The climb is partly an illusion. When dozens of similar models are compared on 940 rows, the luckiest one looks best. Its advantage of {v1h['val'] - v1h['test']:.3f} over the test score is more than two validation standard errors.</p>
<h2>What the logs showed, across all early runs</h2>
<div class="g2"><div class="tile"><b>Chasing noise</b><p>0 of 19 seed re-runs beat the best result by more than one standard error. Neither did any of 34 pure training tweaks of a working model.</p></div>
<div class="tile"><b>Repeating a collapse</b><p>A fine-tune fell to chance (0.510). The next experiment used the same settings with another seed and fell again (0.518).</p></div>
<div class="tile"><b>Running out of money</b><p>One coupon run was stopped at 18.87 RMB, before it could make its closing decision: the next call might have crossed the cap.</p></div>
<div class="tile"><b>Losing the line</b><p>Long answers hit a 600-second read timeout. Three such calls in one run blocked the client, so only 4 of 7 experiments were made.</p></div></div>
<p style="margin-top:4mm">None of these shows up in an accuracy table. All of them are in the event log.</p>"""))

    P.append(page(7, "Chapter 4", f"""<h1>Teaching it to doubt</h1>
<p class="lead">We did not train the LLM. We changed what it sees, what it must justify, and what it may do next.</p>
<table class="t"><tr><th>What went wrong</th><th>What we changed</th></tr>
<tr><td>Noise mistaken for progress</td><td>Validation noise in every prompt; a one-standard-error rule for choosing ensembles</td></tr>
<tr><td>The same idea over and over</td><td>Experiments are labelled data, model or training; three without a gain force a switch</td></tr>
<tr><td>Confident but false claims</td><td>Reviews cite evidence that the runner verifies</td></tr>
<tr><td>Lessons forgotten between runs</td><td>General findings from 187 experiments are written into the prompts, with no dataset name</td></tr>
<tr><td>Experiments on weak models</td><td>Linear models, MLPs, bag-of-words models and from-scratch CNNs left the catalog</td></tr>
<tr><td>Budget and network failures</td><td>Early wrap-up, streamed replies, a pause before retrying</td></tr></table>
<h2>A cheap exam: replaying single decisions</h2>
<p>Our logs hold everything the agent knew before each decision, so we can rebuild that moment and ask the new prompts the same question for about half an RMB. A checker marks known mistakes; we replayed nine of them.</p>
{replay_table()}
<p>Replay 1 exposed a loophole: the prompt still allowed seed copies “to gather ensemble members”. We closed it and the seed re-runs disappeared. Three caveats matter:</p>
<ul><li>Two “fixed” answers raised <code>max_length</code>, which cannot help here. Our checker estimates length from characters and missed it.</li>
<li>In replay 2 the checker flagged one answer. We judged the flag wrong, because the agent was repairing a collapse, and <b>then changed the checker</b>. Zero flags under the new rule is therefore not independent evidence. The new rule also clears two of the nine original mistakes.</li>
<li>An earlier attempt failed on a network fault and is booked at its worst case: {rep:.2f} RMB for all three.</li></ul>"""))

    q = quote
    P.append(page(8, "Chapter 5", f"""<h1>The submitted runs: coupon</h1>
<p class="lead">Nine experiments, 86 minutes, and a decision to leave three experiments unused.</p>
{figure(CHARTS.setdefault("coupon", run_chart(COUPON, 0.73, 0.78, 0.01, 2030, {1: ("first baseline", 0, -14, "middle"), 3: ("venue feature", 0, -14, "middle"), 4: ("random forest", 0, 22, "middle"), 8: ("extra trees", 0, 22, "middle"), 9: ("delivered", 0, -18, "middle")})), f"<b>Figure 4. Every experiment of the coupon run.</b> All unlabelled points are gradient boosting. The circled model was delivered: validation {c['val']:.4f}, test {c['test']:.4f}.")}
<p><b>An idea that worked.</b> The second experiment tried ordered categories and gained nothing. The agent then combined two facts: which kind of venue the coupon is for, and how often this driver visits that kind of venue. It wrote the code itself and checked how informative the new column was on training rows.</p>
<div class="q">{q(COUPON, 3, "it directly encodes the dominant coupon/CoffeeHouse interaction")}<small>Decision 3. Validation rose from 0.748 to 0.763, about 1.6 standard errors.</small></div>
<p><b>A rule that bit.</b> Three more feature ideas moved nothing, so the category rule forced a change.</p>
<div class="q">{q(COUPON, 8, "The last three experiments (5, 6, 7) are all data changes")}<small>Decision 8. It switched to extra trees, which did worse, and then to class weights.</small></div>
<p><b>Knowing when to stop.</b></p>
<div class="q">{q(COUPON, 10, "No remaining experiment can plausibly improve the best validation score by more than noise.")}<small>Decision 10, with three experiments and 11 RMB still available.</small></div>
<p class="sm">The agent also declined an ensemble that would have scored 0.770 on validation, because the gain was below one standard error.</p>"""))

    P.append(page(9, "Chapter 5, continued", f"""<h1>The submitted runs: headlines</h1>
<p class="lead">It starts with a failure. What matters is the next step.</p>
{figure(CHARTS.setdefault("headlines", run_chart(HEAD, 0.70, 0.80, 0.02, 940, {2: ("pair-swap on", 0, -14, "middle"), 3: ("multilingual", 16, 4, "start"), 5: ("no change at all", 0, -14, "middle"), 7: ("delivered", 0, -18, "middle"), 8: ("flagged", 0, 22, "middle")}, 290)), f"<b>Figure 5. Every experiment of the headline run.</b> Red marks fell to chance and lie below the axis. Delivered: experiment 7, validation {h['val']:.4f}, test {h['test']:.4f}.")}
<div class="g2"><div><div class="q" style="font-size:10.2pt">{q(HEAD, 1, "Pair-swap augmentation is not enabled because the task does not state that swapping the two headlines reverses the label.")}<small>Decision 1. Result: 0.522, a coin flip.</small></div>
<div class="q" style="font-size:10.2pt">{q(HEAD, 2, "This implies the label is order-sensitive (which headline is clickbait), so swapping the two headlines flips the label.")}<small>Decision 2, after reading its own most confident mistakes. Result: 0.767, with a larger model as well.</small></div></div>
<div><div class="q" style="font-size:10.2pt">{q(HEAD, 5, "headline_B max is 195 characters while exp2 used max_length 128, so some discriminative suffix may be truncated.")}<small>Decision 5. A reasonable guess from a profile that counts characters.</small></div>
<div class="q" style="font-size:10.2pt">{q(HEAD, 6, "Exp5 max_length 256 reproduced exp2 exactly (disagreement 0.0), so truncation is not the bottleneck.")}<small>Decision 6. The agent caught it one experiment later.</small></div></div></div>
<p><b>Why it was never truncation.</b> We measured it afterwards: the longest training or validation pair is 86 tokens, so 128 was always enough. The profile should report tokens.</p>
<p><b>The second half added little.</b> Experiment 7 appended shared words and lengths to each headline and reached 0.777. That is 0.0096 above experiment 2, less than one standard error (0.0136), and it faded on the test set. Experiment 10 collapsed to 0.500 after it added numeric tags; a collapse of this kind can also be bad luck.</p>
<p><b>One slip.</b> The agent called experiment 8 a training change, but it also altered the feature code. Our checker labels it a fourth data change in a row, which the rules forbid. The rule is only a prompt instruction; nothing enforces it.</p>"""))

    P.append(page(10, "Chapter 6", f"""<h1>The scoreboard</h1>
<p class="lead">Every completed formal run, in time order, including the ones we would rather forget.</p>
<figure><div class="g2"><div>{scoreboard('coupon')}</div><div>{scoreboard('headlines')}</div></div>
<figcaption><b>Figure 6. Validation against test.</b> Hollow: validation score of the delivered model. Filled: its test score, with one standard error either side. The shaded row is the submitted run. Labels are development versions (see the appendix). On headlines the test score usually falls short of validation. On coupon it is usually higher, so optimism is not a universal law.</figcaption></figure>
<h2>Is the submitted version better?</h2>
<p>Runs share the same test rows, so the right comparison is paired: on which rows does one model succeed where the other fails? We ran an exact McNemar test of the submitted run against each of the {len(others)} other completed runs.</p>
<table class="t"><tr><th>Compared with</th><th class="r">Coupon difference</th><th class="r">p</th><th class="r">Headline difference</th><th class="r">p</th></tr>
<tr class="hi"><td>v1: up to 50 experiments, ensembles</td><td class="r">{pc['diff']:+.4f}</td><td class="r">{pc['p']:.3f}</td><td class="r">{ph['diff']:+.4f}</td><td class="r">{ph['p']:.3f}</td></tr>
<tr><td>v3: up to 15 experiments, Optuna</td><td class="r">{PAIRED['20261116-144759-coupon-efc429']['diff']:+.4f}</td><td class="r">{PAIRED['20261116-144759-coupon-efc429']['p']:.3f}</td><td class="r">{PAIRED['20261116-144801-headlines-065f8a']['diff']:+.4f}</td><td class="r">{PAIRED['20261116-144801-headlines-065f8a']['p']:.3f}</td></tr>
<tr><td>v6: lessons, 5 experiments</td><td class="r">{PAIRED['20261121-073934-coupon-5107d7']['diff']:+.4f}</td><td class="r">{PAIRED['20261121-073934-coupon-5107d7']['p']:.3f}</td><td class="r">{PAIRED['20261121-073934-headlines-b6a171']['diff']:+.4f}</td><td class="r">{PAIRED['20261121-073934-headlines-b6a171']['p']:.3f}</td></tr>
<tr><td>v7: one review, 5 experiments</td><td class="r">{PAIRED['20261121-101158-coupon-b1f2b1']['diff']:+.4f}</td><td class="r">{PAIRED['20261121-101158-coupon-b1f2b1']['p']:.3f}</td><td class="r">{PAIRED['20261121-101158-headlines-249857']['diff']:+.4f}</td><td class="r">{PAIRED['20261121-101158-headlines-249857']['p']:.3f}</td></tr></table>
<p class="sm">Difference = submitted minus other; negative means the other run was better. p-values are two-sided and not corrected for the {len(others)} comparisons.</p>
<p><b>Version 1 scored higher on both tasks.</b> The headline gap would not survive a correction for {len(others)} comparisons, but both gaps point the same way. A plausible cause: v1 delivered an ensemble on both tasks, which our later rules discourage. Some of what we called noise may have been a small real gain.</p>
<p><b>The submitted run clearly beats</b> {len(worse)} earlier headline runs: one from the earliest version and one hit by the fp16 bug. Against every run from v2 on, apart from that buggy one, no difference is distinguishable from chance. We did not go back to v1, because picking a version by its test score is exactly what the rules forbid.</p>"""))
    assert len(better) == 1 and better[0]["run"] == V1_HEAD

    P.append(page(11, "Chapter 7", f"""<h1>The bill, and other tasks</h1>
<p class="lead">Every formal run stayed below 20 RMB, and we know where the money went.</p>
{figure(cost_chart(), f"<b>Figure 7. LLM cost of all {len(DATA['runs'])} formal-mode runs.</b> The submitted runs are labelled. Together the runs cost {total:.2f} RMB at the course's prices; replays add {rep:.2f}.")}
<table class="t"><tr><th>Submitted run</th><th class="r">Calls</th><th class="r">Input tokens</th><th class="r">Output tokens</th><th class="r">Cost (RMB)</th><th class="r">Truncated replies</th><th class="r">Unknown usage</th><th class="r">Minutes</th></tr>
""" + "".join(f"<tr><td>{n}</td><td class='r'>{r['calls']}</td><td class='r'>{r['in_tokens']:,}</td><td class='r'>{r['out_tokens']:,}</td><td class='r'>{r['cost']:.2f}</td><td class='r'>{r['empty']}</td><td class='r'>{r['unresolved']}</td><td class='r'>{r['minutes']:.0f}</td></tr>" for n, r in (("Coupon", c), ("Headlines", h))) + f"""</table>
<p>DeepSeek-V4-Pro (released 2026-08-13) is billed at its peak price for every call, 1.32 and 3.96 USD per million input and output tokens, converted at 6.7192. Off-peak calls are therefore overstated, never understated. Reasoning tokens count as output.</p>
<h2>Does it work beyond the two tasks?</h2>
<p>The unseen task may be an image task, or have many classes. We ran the pipeline on three public datasets with the rule-based planner, which uses no LLM: profile, experiments, selection, one test evaluation, and <code>predict</code> on two of the saved models.</p>
<div class="g3"><div class="tile"><b>Covertype</b><p>Tabular, 7 classes, 6,000 training rows</p><div class="num" style="color:{BLUE};margin-top:2mm">0.668</div><div class="cap">test macro F1, soft-voting ensemble</div></div>
<div class="tile"><b>20 Newsgroups</b><p>One text column, 5 topics, 2,000 training rows</p><div class="num" style="color:{BLUE};margin-top:2mm">0.891</div><div class="cap">test macro F1, roberta-base</div></div>
<div class="tile"><b>CIFAR-10</b><p>Images, 10 classes, 3,000 training images</p><div class="num" style="color:{BLUE};margin-top:2mm">0.878</div><div class="cap">test accuracy, ResNet-18</div></div></div>
<p style="margin-top:4mm">These are small subsets and not comparable with published results. They show that the pipeline runs, not that the LLM planner makes good choices there: it has not been tried on images or on more than two classes.</p>"""))

    P.append(page(12, "Chapter 8", f"""<h1>What we would not claim</h1>
<p class="lead">A report about doubt should end by applying it to itself.</p>
<div class="g2">
<div class="tile"><b>The test scores were not hidden from us</b><p>No code used them, and no run could see them. But we saw a test score after each formal run while we kept changing the design, including the final move from 5 to 12 experiments. Treat the submitted scores as slightly optimistic.</p></div>
<div class="tile"><b>Our best score is not submitted</b><p>Version 1 scored {v1c['test']:.4f} and {v1h['test']:.4f}. We changed the agent for cost and behaviour. It is cheaper than v1 and repeats itself less; it is not more accurate.</p></div>
<div class="tile"><b>One run per version</b><p>LLM decisions vary between runs. With one run per version and task, we cannot separate a better design from a luckier trajectory.</p></div>
<div class="tile"><b>The lessons come from these two tasks</b><p>They are phrased generally and name no dataset, but they were counted on the released tasks. Some, such as pair-swap for compared texts, may help these tasks more than an unseen one.</p></div>
<div class="tile"><b>Pair-swap still costs a failure</b><p>The catalog says to enable it only if the task states that order matters, and the agent never reads the description. In the last two versions the first headline experiment collapsed for this reason.</p></div>
<div class="tile"><b>Lengths are counted in characters</b><p>In both v7 and v8 the agent raised the sequence length for nothing. A profile in tokens would prevent it.</p></div>
<div class="tile"><b>Thin safety net</b><p>Text relies on transformers and images on a pretrained ResNet. Without a GPU they are slow, and without cached or downloadable weights there is nothing to fall back on. ResNet-50 is not cached.</p></div>
<div class="tile"><b>Prompt rules are requests</b><p>The controller enforces limits and validity. The category rule and the ban on seed re-runs are only instructions, and experiment 8 of the headline run broke one.</p></div>
<div class="tile"><b>Optimistic selection remains</b><p>The one-standard-error rule only chooses between an ensemble and a single model. Among single models the highest validation score still wins, as on headlines ({h['val']:.3f} against {h['test']:.3f}).</p></div>
<div class="tile"><b>Prices are read from today's page</b><p>The official page shows current prices. We could not retrieve the exact page of 2026-10-21, and therefore book the higher peak price throughout.</p></div></div>
<h2>What we would do next</h2>
<p>Report token lengths in the profile. Let the agent test pair-swap cheaply before its first full experiment. Enforce the category rule in the controller. Revisit ensembles of diverse models with repeated runs, judged on fresh data, to learn whether our doubt threw away a real gain.</p>"""))

    P.append(page(13, "Chapter 9", """<h1>Check our work</h1>
<p class="lead">Everything above can be traced to a file.</p>
<table class="t"><tr><th>What</th><th>Where</th></tr>
<tr><td>Run a task</td><td><code>python main.py run --task configs/tasks/coupon.yaml --mode formal</code></td></tr>
<tr><td>Predict with a saved model</td><td><code>python main.py predict --model &lt;model&gt; --data &lt;data&gt; --output &lt;csv&gt;</code></td></tr>
<tr><td>Replay recorded decisions</td><td><code>python main.py replay outputs/&lt;run&gt; --flagged-only</code></td></tr>
<tr><td>Environment</td><td>Python 3.11, <code>requirements.txt</code>, setup in <code>README.md</code>; API key only from <code>SUPERAGENT_API_KEY</code></td></tr>
<tr><td>Coupon submission</td><td><code>outputs/20261121-120449-coupon-222314/</code></td></tr>
<tr><td>Headline submission</td><td><code>outputs/20261121-120449-headlines-2caf95/</code></td></tr>
<tr><td>In each folder</td><td><code>final_model.joblib</code>, <code>test_predictions.csv</code>, <code>summary.json</code>, <code>report.md</code>, <code>events.jsonl</code></td></tr>
<tr><td>Prices and their sources</td><td><code>configs/model_prices.yaml</code></td></tr>
<tr><td>Tests</td><td><code>python -m pytest -q</code>: 105 tests on synthetic data with a simulated LLM</td></tr>
<tr><td>This report</td><td><code>docs/report/</code>: extraction, paired tests and layout. Quotations are matched word for word against the logs when the report is built.</td></tr></table>
<p>The agent code, configuration and tests are unchanged since commit da000c6, which produced both submitted runs. Model training is seeded. The LLM is not, so a new run takes a different path; a saved model repeats its predictions.</p>
<p>The runs used one Windows 11 machine with an RTX 5060 (8 GB). Both submitted runs were started at the same time as independent processes.</p>
<h2>Compliance at a glance</h2>
<table class="t"><tr><th>Rule</th><th>How it is met</th></tr>
<tr><td>Same agent, no task identity</td><td>No task or dataset names in the agent; a unit test checks that the prompt lessons name none</td></tr>
<tr><td>No human steering</td><td>Decisions, reviews and stop reasons of each run are in <code>events.jsonl</code></td></tr>
<tr><td>Test for final evaluation only</td><td>Loaded once by the runner, after model selection. Developers did see earlier test scores (chapter 8)</td></tr>
<tr><td>Permitted LLM, at most 20 RMB</td><td>DeepSeek-V4-Pro; 8.98 and 8.56 RMB; worst case reserved before every call</td></tr>
<tr><td>Honest usage records</td><td>Provider token counts; unknown usage booked at its upper bound</td></tr></table>
<h2>AI tool usage statement</h2>
<p>We used the AI coding assistant Claude Code for design discussions, writing and refactoring code and tests, debugging, analysing logs, and drafting documentation, figures and this report. It launched and monitored formal runs at our request, but took no decision inside them: experiments and models were chosen by the SuperAgent, whose only LLM is DeepSeek-V4-Pro through the metered client. The illustrations are vector drawings generated by code from our run data; no image-generation model was used. The team is responsible for the submitted code and text.</p>"""))

    rows = ""
    for r in DATA["runs"]:
        note = NOTES.get(r["run"][:15], "")
        if r["run"].startswith("20261116-091200-headlines"):
            note = "stopped by the 240-minute limit"
        if r["run"] == COUPON:
            note = "submitted; agent stopped by itself"
        if r["run"] == HEAD:
            note = "submitted"
        hi = " class='hi'" if r["run"] in (COUPON, HEAD) else ""
        f = lambda v: "—" if v is None else f"{v:.4f}"
        rows += (f"<tr{hi}><td>{r['run'][:15]}</td><td>{r['task']}</td><td>{version(r['run'])}</td><td class='r'>{len(r['experiments'])} / {r['cap']}</td>"
                 f"<td class='r'>{f(r['val'])}</td><td class='r'>{f(r['test'])}</td><td class='r'>{r['cost']:.2f}</td><td class='r'>{r['calls']}</td><td class='r'>{r['unresolved']}</td><td>{note}</td></tr>")
    P.append(page(14, "Appendix", f"""<h1>Every formal run</h1>
<p>All {len(DATA['runs'])} runs in formal mode with the LLM planner, including failed and aborted ones. “Exp.” is experiments made and allowed; “unk.” counts calls with unknown usage.</p>
<style>.ap td,.ap th{{font-size:8.1pt;padding:.75mm 1.2mm!important}}</style>
<table class="t ap"><tr><th>Run</th><th>Task</th><th>Version</th><th class="r">Exp.</th><th class="r">Validation</th><th class="r">Test</th><th class="r">RMB</th><th class="r">Calls</th><th class="r">Unk.</th><th>Note</th></tr>{rows}</table>
<h2>Versions</h2>
<table class="t ap"><tr><th>Version</th><th>Main change</th></tr>
<tr><td>early</td><td>First LLM planner, 4,096 output tokens, up to 12 experiments</td></tr>
<tr><td>v1</td><td>One call per step, up to 50 experiments</td></tr>
<tr><td>v2</td><td>Research reviews before each decision, diagnostics, LLM feature code</td></tr>
<tr><td>v3</td><td>Optuna search inside an experiment, up to 15 experiments</td></tr>
<tr><td>v4</td><td>Noise in the prompt, one-standard-error rule, wrap-up threshold, collapse detection</td></tr>
<tr><td>v4b</td><td>v4 with a patch to the ML engine that introduced the fp16 failure</td></tr>
<tr><td>v5</td><td>Exploration categories, fact check, fp16 fix</td></tr>
<tr><td>v6</td><td>Streaming, general lessons, replay-tested prompts, 5 experiments</td></tr>
<tr><td>v7</td><td>One review per decision, weak model families removed</td></tr>
<tr><td>v8</td><td>Up to 12 experiments (submitted)</td></tr></table>"""))

    export = {"cover_art": (art, "#0c1d29"), "architecture": (architecture(), "#ffffff"), "decision_loop": (loop(), "#ffffff"),
              "v1_headlines": (v1_chart(), "#ffffff"), "coupon_run": (CHARTS["coupon"], "#ffffff"), "headline_run": (CHARTS["headlines"], "#ffffff"),
              "scoreboard_coupon": (scoreboard("coupon"), "#ffffff"), "scoreboard_headlines": (scoreboard("headlines"), "#ffffff"),
              "cost": (cost_chart(), "#ffffff")}
    export_figures(export)
    doc = f"<!doctype html><html lang='en'><meta charset='utf-8'><title>Learning to Doubt</title><style>{CSS}</style><body>{''.join(P)}</body></html>"
    out = HERE / "report.html"
    out.write_text(doc, encoding="utf-8")
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if exe is None:
        sys.exit("Chrome or Edge is needed to print report.html to PDF")
    pdf = HERE / "report_story.pdf"  # the academic report.pdf is built by docs/paper/build.py
    pdf.unlink(missing_ok=True)
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", out.as_uri()],
                   check=True, capture_output=True, timeout=120)
    print("wrote", pdf, pdf.stat().st_size // 1024, "KB; total", round(total, 2), "replays", round(rep, 2), "experiments", n_exp,
          "v1 seeds", seeds, "clearly worse", [r["run"] for r in worse])


if __name__ == "__main__":
    build()
