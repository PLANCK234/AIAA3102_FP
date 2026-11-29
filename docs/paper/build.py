"""Build the report: assertions -> figures -> appendix table -> XeLaTeX -> report.pdf at the repository root.

    python docs/paper/build.py [--site URL]

Needs XeLaTeX and BibTeX (MiKTeX or TeX Live) with Times New Roman and SimSun available.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO_URL = "https://github.com/PLANCK234/AIAA3102_FP"
FINAL = ("20261121-120449-coupon-222314", "20261121-120449-headlines-2caf95")
NOTES = {
    "20261116-080934": "aborted: price file updated", "20261116-081213": "LLM call failed after 2 experiments",
    "20261116-112321": "aborted: output truncation fix", "20261116-122007": "aborted: console encoding crash",
    "20261116-144759": "budget hard stop before wrap-up", "20261118-171005": "mixed-precision bug",
    "20261120-061907": "3 read timeouts blocked client", "20261121-050450": "aborted: launching session ended",
}


def run(cmd):
    result = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        print(result.stdout[-3000:], result.stderr[-2000:])
        sys.exit(f"failed: {' '.join(cmd)}")


def runs_table():
    sys.path.insert(0, str(HERE))
    from figures import version  # noqa: PLC0415

    data = json.loads((ROOT / "docs/report/data/runs.json").read_text(encoding="utf-8"))
    rows = []
    for r in data["runs"]:
        note = NOTES.get(r["run"][:15], "")
        if r["run"].startswith("20261116-091200-headlines"):
            note = "240-minute limit reached"
        if r["run"] in FINAL:
            note = "submitted" + ("; agent stopped itself" if "coupon" in r["run"] else "")
        f = lambda v: "--" if v is None else f"{v:.4f}"  # noqa: E731
        cells = [r["run"][:15], r["task"], version(r["run"]), f"{len(r['experiments'])}/{r['cap']}", f(r["val"]),
                 f(r["test"]), f"{r['cost']:.2f}", str(r["calls"]), str(r["unresolved"]), note]
        line = " & ".join(cells) + r" \\"
        rows.append(r"\rowcolor{black!6}" + line if r["run"] in FINAL else line)
    tex = [r"\begin{center}\small", r"\setlength{\tabcolsep}{4.5pt}",
           r"\begin{tabular}{@{}lllrrrrrrl@{}}", r"\toprule",
           r"Run & Task & Version & Exp./cap & Val. acc. & Test acc. & RMB & Calls & Unknown & Note \\", r"\midrule",
           *rows, r"\bottomrule", r"\end{tabular}\end{center}",
           r"\noindent Unknown: calls with unknown usage, booked at their worst-case cost and included in RMB. "
           r"Version labels are defined in Appendix~B. Shaded: submitted runs."]
    (HERE / "runs_table.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")


def site(url):
    path = HERE / "site.tex"
    if url or not path.exists():
        note = "."
        path.write_text("\\newcommand{\\repourl}{%s}\n\\newcommand{\\siteurl}{%s}\n\\newcommand{\\sitenote}{%s}\n"
                        % (REPO_URL, url or REPO_URL, note), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", help="URL of the project page")
    args = parser.parse_args()
    py = sys.executable
    subprocess.run([py, str(ROOT / "docs/report/extract_data.py")], check=True, capture_output=True)
    subprocess.run([py, str(HERE / "reflection.py")], check=True, capture_output=True)
    subprocess.run([py, str(HERE / "assertions.py")], check=True, capture_output=True)
    subprocess.run([py, str(HERE / "figures.py")], check=True, capture_output=True)
    runs_table()
    site(args.site)
    for step in (["xelatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], ["bibtex", "main"],
                 ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                 ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]):
        run(step)
    log = (HERE / "main.log").read_text(encoding="utf-8", errors="replace")
    problems = [line for line in log.splitlines() if "undefined" in line.lower() or "Overfull \\hbox" in line]
    shutil.copy(HERE / "main.pdf", ROOT / "report.pdf")
    print("report.pdf written;", len(problems), "warnings")
    for line in problems:
        print("  ", line)


if __name__ == "__main__":
    main()
