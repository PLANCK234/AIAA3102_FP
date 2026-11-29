# Learning to Doubt: a general classification SuperAgent

AIAA 3102 final project (HKUST Guangzhou) · 唐国富 Guofu Tang · 陈泳如 Yongru Chen · 侯伯咏 Boyong Hou

One LLM-driven agent receives an unseen classification task (tabular, text or image; binary or multiclass),
profiles the data, plans and runs its own experiments, selects a model and evaluates it once on the test split,
under a budget of 20 RMB of LLM usage per task. Nobody intervenes during a run.

- **Report:** [report.pdf](report.pdf) (source and build scripts in [docs/paper](docs/paper))
- **Interactive project page:** <https://planck234.github.io/AIAA3102_FP/site/> (source in [docs/site](docs/site))
- **Slides and speaker script:** [docs/report/SuperAgent_presentation.pptx](docs/report/SuperAgent_presentation.pptx), [docs/report/narration.md](docs/report/narration.md)
- **Design notes (Chinese):** [docs/design.md](docs/design.md)

## Results of the submitted version

| Task | Test accuracy (95% CI) | Validation | Experiments | LLM cost | Run folder |
| --- | --- | --- | --- | --- | --- |
| Coupon acceptance (tabular) | **0.7718** (0.755–0.788) | 0.7650 | 9 of 12 (agent stopped) | 8.98 RMB | `outputs/20261121-120449-coupon-222314` |
| Headline click-through (text pairs) | **0.7522** (0.737–0.767) | 0.7766 | 12 of 12 | 8.56 RMB | `outputs/20261121-120449-headlines-2caf95` |

Both runs used commit `da000c6` and DeepSeek-V4-Pro. Section 6 of the report compares them with every other
formal run; our first, less constrained version scored slightly higher (paired McNemar p = 0.071 and 0.036,
uncorrected).

## Setup

```bash
# Python 3.11; a CUDA build of PyTorch is recommended for text and image tasks
pip install -r requirements.txt
python -m pytest -q          # 105 offline tests on synthetic data with a simulated LLM
python main.py smoke         # the whole pipeline on synthetic data, no LLM
```

LLM runs read the key from an environment variable only (never from a file):

```bash
export SUPERAGENT_API_KEY=<your key>           # PowerShell: $env:SUPERAGENT_API_KEY = "<your key>"
export SUPERAGENT_MODEL=DeepSeek-V4-Pro         # optional; default in configs/settings.yaml
```

The default endpoint is the HKUST(GZ) course gateway; set `SUPERAGENT_BASE_URL` for another OpenAI-compatible
provider.

## Reproducing

| Command | What it does |
| --- | --- |
| `python main.py run --task configs/tasks/coupon.yaml --mode formal` | Formal run: LLM planning, model selection on validation, one test evaluation |
| `python main.py run --task configs/tasks/headlines.yaml --mode formal` | Same for the headline task |
| `python main.py run --task configs/tasks/coupon.yaml` | Development run with the rule-based planner; no LLM, no test split |
| `python main.py predict --model outputs/<run>/final_model.joblib --data <file> --output pred.csv` | Predict with a saved model (CSV, TSV, NPY or an image folder) |
| `python main.py replay outputs/<run> --flagged-only` | Re-ask recorded decisions with the current prompts (billed) |
| `python docs/paper/build.py` | Recompute every number in the report from the logs and rebuild `report.pdf` (needs XeLaTeX) |

Model training is seeded, but LLM sampling is not, so a new formal run takes a different path. A saved model
reproduces its predictions exactly.

A new task needs only a task file: copy [configs/tasks/TEMPLATE.yaml](configs/tasks/TEMPLATE.yaml) and fill in the
modality, task type, metric, label column and paths. The free-text `description` is dropped on loading, so the
agent never sees a task name.

## What is in `outputs/`

For every formal run (25, including failed and aborted ones) the repository keeps:

| File | Content |
| --- | --- |
| `events.jsonl` | Complete audit log: every LLM call (reserved cost, provider tokens, price, cost), review, decision with its reason, experiment configuration, result and diagnostics |
| `summary.json`, `report.md` | Run summary: experiments, delivered model, test metrics, LLM usage |
| `test_predictions.csv` | Test predictions with class probabilities |

The coupon model of the submitted run is included (`final_model.joblib`, 1 MB). The fine-tuned transformer of the
headline run (about 420 MB) exceeds GitHub's file limit and is not in the repository. `outputs/replays/` holds the
offline replays and `outputs/validation_runs/` the pipeline checks on public data.

## Code layout

```text
main.py      command-line entry point
agent/       LLM client with budget accounting, prompts, planner, controller (never imports tools/ or models/)
tools/       data loading, profiling, algorithm catalogue, training, Optuna tuning, diagnostics, feature-code checks
models/      tree models, transformer fine-tuning, pretrained ResNet, soft-voting ensemble
runtime/     shared data contract, runner (the only module that combines agent and tools), budget, logging, replay
configs/     settings, official model prices, task files
tests/       pytest suite (synthetic data, simulated LLM provider)
docs/        report sources, project page, slides, design notes
```

## Data

`in_vehicle_coupon_recommendation/` is the UCI *In-Vehicle Coupon Recommendation* dataset (UCI ID 603) in the
course's split. `headlines_ctr_clean/` is the headline task as released by the course. See the README in each
folder for the columns and splits.
