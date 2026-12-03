<p align="center">
  <img src="docs/assets/banner.svg" alt="SuperAgent: an LLM plans the experiments, nothing runs unchecked" width="100%">
</p>

<p align="center">
  <img alt="Python 3.11" src="https://img.shields.io/badge/python-3.11-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-deep%20models-EE4C2C?style=flat-square&logo=pytorch&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-tabular-F7931E?style=flat-square&logo=scikitlearn&logoColor=white">
  <img alt="Optuna" src="https://img.shields.io/badge/Optuna-tuning-4A6EE0?style=flat-square">
  <img alt="LLM" src="https://img.shields.io/badge/LLM-any%20OpenAI--compatible-8B6CFF?style=flat-square">
  <img alt="Tests" src="https://img.shields.io/badge/tests-105%20passing-3DDC97?style=flat-square">
</p>

<p align="center">
  <b><a href="https://planck234.github.io/superagent-automl/site/">Project page</a></b> ·
  <a href="#-examples">Examples</a> ·
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-how-it-works">How it works</a> ·
  <a href="#-bring-your-own-task">Your own task</a>
</p>

<br>

**SuperAgent is an autonomous AutoML agent for classification.** Hand it a task file and data (tables, text or
images, binary or multiclass) and walk away: it profiles the data, reasons about what to try, runs and tunes its own
experiments, decides when to stop, and evaluates the chosen model exactly once on the test split. The LLM does the
thinking and nothing else; every proposal is checked, every token is paid for before it is sent, and every decision
lands in an audit log.

<table>
<tr>
<td align="center" width="33%"><sub>IMAGE · 102 CLASSES</sub><br><b><a href="examples/flowers102">Flowers102</a></b><br><h2>93.5%</h2><sub>test accuracy · 5 experiments · ¥6.24 · stopped itself</sub></td>
<td align="center" width="33%"><sub>TABULAR · BINARY</sub><br><b><a href="examples/coupon">Coupon acceptance</a></b><br><h2>77.2%</h2><sub>test accuracy · 9 of 12 experiments · ¥8.98 · stopped itself</sub></td>
<td align="center" width="33%"><sub>TEXT PAIRS · BINARY</sub><br><b><a href="examples/headlines">Headline click-through</a></b><br><h2>75.2%</h2><sub>test accuracy · 12 of 12 experiments · ¥8.56</sub></td>
</tr>
</table>

<p align="center"><sub>Every number above comes from an unattended run whose complete log is in <a href="examples">examples/</a>.</sub></p>

## ✦ Why

AutoML libraries search a fixed space blindly. Telling an LLM "go train a model" hands it the keys to your files,
your GPU and your wallet. SuperAgent sits in between: **the LLM reasons, a deterministic engine executes, and a runner
in the middle checks everything that crosses the line.**

| | |
| --- | --- |
| 🧠 **Reasons like a researcher** | Names the bottleneck, proposes alternatives across data, model and training, and states why the next experiment is worth running. |
| 🔍 **Fact-checked** | Every number the LLM quotes must exist in the experiment log or the data profile; anything else is flagged before it decides. |
| 🧪 **Sandboxed feature code** | LLM-written `transform(df)` runs isolated, under a time limit, and must be row-independent, which rules out leakage. |
| 💸 **Paid before it is sent** | The worst-case cost of each call is reserved first; a call that would break the budget is never made. |
| 🔒 **Test split read once** | Selection uses validation only; the test split is opened after the model is fixed. |
| 🛑 **Knows when to stop** | Sees the validation noise level and stops when nothing left can beat it, instead of burning the budget. |

## ✦ How it works

<p align="center">
  <img src="docs/assets/architecture.svg" alt="Agent proposes, runner checks and records, engine executes" width="92%">
</p>

| Part | Does | Never |
| --- | --- | --- |
| **Agent** `agent/` | Reviews the evidence, proposes up to three candidates, chooses exactly one experiment with its reasoning | Trains a model, reads a file, writes a prediction |
| **Runner** `runtime/` | Runs the loop, validates proposals, enforces experiment / time / budget caps, logs every event, selects and delivers | Lets the LLM near the test split |
| **Engine** `tools/` `models/` | Profiles data, trains, tunes with Optuna, diagnoses, predicts | Calls an LLM |

### One experiment

```mermaid
flowchart LR
    R["🧠 Review<br/>bottleneck + ≤3 candidates"]:::llm --> F["🔍 Fact check<br/>quoted numbers vs log"]:::chk
    F --> C["🧪 Code check<br/>sandbox · row independence"]:::chk
    C --> D["🧠 Decide<br/>one experiment, or stop"]:::llm
    D --> V["✅ Validate<br/>catalogue · ranges · caps"]:::chk
    V --> T["⚙️ Train · tune<br/>Optuna on training folds"]:::eng
    T --> G["📊 Diagnose<br/>fit gap · weak classes · noise"]:::eng
    G -. evidence .-> R
    D -- stop --> S["🏁 Select · refit · test once"]:::chk
    classDef llm fill:#fff1e8,stroke:#ff8a4c,color:#5a2a10
    classDef chk fill:#f4f2ec,stroke:#a8a290,color:#33302a
    classDef eng fill:#eaf2ff,stroke:#6aa8ff,color:#123a6b
```

<details>
<summary><b>The details: state, checks, budget and selection</b></summary>

1. **Review.** The LLM sees a JSON state: task metadata, a data profile (types, missing rates, cardinalities, text
   lengths, image sizes, a few unlabeled rows), the model catalogue with parameter ranges, every past experiment with
   its diagnostics, the validation noise level and the remaining experiments, time and budget.
2. **Fact check.** Every claim must cite an experiment or the data profile; the runner checks that each quoted number
   actually appears there and marks the claim unverified otherwise.
3. **Code check.** Optional feature code must pass a static check (no imports, file access, dunder names or `eval`),
   run in an isolated subprocess under a time limit, and be *row-independent*: transforming two halves must equal
   transforming the whole.
4. **Decide and validate.** Exactly one experiment as JSON, or stop. Unknown algorithms, out-of-range parameters,
   duplicates and unsafe code go back with the error for a retry; a rule-based planner takes over a step whose
   replies stay invalid.
5. **Train and diagnose.** Fit gap, per-class recall, weak slices, collapse detection and the value of averaging with
   the current best come back as evidence for the next review.

**Selection.** The best validation score wins; a single model within one standard error of an ensemble is preferred.
Tree models are refit on train + validation; deep models keep their validated weights. Then, and only then, the test
split is read.

**Budget.** Before each call the client bounds the input tokens from the prompt's UTF-8 length and reserves the worst
case (input bound + maximum output) against what is left; afterwards the provider's real token counts are booked.
Calls with unknown usage are booked at their reserved upper bound, so the logged cost can only overstate. Prices live
in [configs/model_prices.yaml](configs/model_prices.yaml) (standard peak prices, no cache discounts).

</details>

### Model catalogue

| Modality | What the agent can run |
| --- | --- |
| 🧮 Tabular | Histogram gradient boosting (native categorical splits), random forest, extra trees; each with optional Optuna search (TPE, median pruning) on training folds only |
| 📝 Text | Fine-tuned DistilRoBERTa, RoBERTa-base, multilingual BERT; text pairs encoded as pairs, optionally with *pair-swap* augmentation |
| 🖼️ Image | ImageNet-pretrained ResNet-18 / ResNet-50, fine-tuned with crop / flip augmentation |
| 🧩 Any | Soft-voting ensemble over saved validation probabilities |

## ✦ Examples

Each folder under [examples/](examples) holds a task file, the data (or a script that fetches it) and the complete
log of one unattended run with DeepSeek-V4-Pro as the planner.

### 🌸 Flowers102: reading the data, not just the leaderboard

102 species, **ten training images per class.** The agent's own trajectory:

```text
exp 1  ResNet-18 · 224 px            val 0.9088   strong baseline to measure noise against
exp 2  ResNet-18 · 320 px            val 0.9343   "images are ~667×500, 224 px discards detail"  (+3.3 SE)
exp 3  ResNet-50 · 320 px            val 0.9441   resolution at its maximum, so try capacity
exp 4  average(2, 3)                 val 0.9520   the two disagree on 7% of images
exp 5  ResNet-50 · lower lr · 20 ep  val 0.9324   last plausible lever; no gain
stop   "catalog exhausted and no ensemble gain above noise"
test   0.9351   (read once)          63 min · 6.24 RMB
```

### 📰 Headlines: learning from its own mistakes

Its first fine-tune scored **0.52**, a coin flip. Reading its most confident mistakes, the agent noticed that the
label *compares* two headlines, so swapping them must flip the label. The next experiment, RoBERTa with that
**pair-swap augmentation**, reached **0.767** in one step. Test accuracy 0.7522 after 12 experiments.

### 🎟️ Coupon: a sanity check

A small tabular task, and frankly an easy one: tuned trees are hard to beat here and a rule-based run without any LLM
gets close. The agent wrote one useful feature (the coupon's venue type crossed with how often the driver visits such
venues), then **stopped after 9 of 12 experiments** on its own.

| Example | Test | Validation | Experiments | LLM cost | Time |
| --- | ---: | ---: | --- | ---: | ---: |
| [flowers102](examples/flowers102) | **0.9351** | 0.9520 | 5, stopped itself | 6.24 RMB | 63 min |
| [coupon](examples/coupon) | **0.7718** | 0.7650 | 9 of 12, stopped itself | 8.98 RMB | 86 min |
| [headlines](examples/headlines) | **0.7522** | 0.7766 | 12 of 12 | 8.56 RMB | 136 min |

## ✦ Quick start

```bash
pip install -r requirements.txt   # Python 3.11; a CUDA build of PyTorch is recommended for text and images
python -m pytest -q               # offline suite: synthetic data, simulated LLM
python main.py smoke              # the whole pipeline on synthetic data, no LLM
```

Point it at any OpenAI-compatible endpoint. The key is read from the environment only, never from a file:

```bash
export SUPERAGENT_API_KEY=<your key>                  # PowerShell: $env:SUPERAGENT_API_KEY = "<your key>"
export SUPERAGENT_MODEL=DeepSeek-V4-Pro                # optional, default in configs/settings.yaml
export SUPERAGENT_BASE_URL=https://api.deepseek.com    # optional
```

Then run an example:

```bash
python main.py run --task examples/coupon/task.yaml --mode formal
python examples/flowers102/prepare_data.py examples/flowers102/data   # downloads the images
python main.py run --task examples/flowers102/task.yaml --mode formal
```

## ✦ Bring your own task

One YAML file. Copy [examples/TEMPLATE.yaml](examples/TEMPLATE.yaml) next to your data:

```yaml
modality: image            # tabular | text | image
task_type: multiclass      # binary | multiclass
metric: accuracy           # accuracy | f1_macro | balanced_accuracy
target_column: label
train_path: data/train     # CSV, TSV, NPY arrays, or an image folder root/<class>/<image>
validation_path: data/val  # or validation_fraction: 0.2
test_path: data/test       # read once, after the model is chosen
```

The free-text `description` is dropped on loading, so the agent never sees a dataset's name and cannot recall a
canned solution.

<details>
<summary><b>Commands</b></summary>

| Command | What it does |
| --- | --- |
| `python main.py run --task <task.yaml> --mode formal` | LLM planning, selection on validation, one test evaluation |
| `python main.py run --task <task.yaml>` | Development run with the rule-based planner: no LLM, no test split |
| `python main.py predict --model <run>/final_model.joblib --data <file> --output pred.csv` | Predict with a saved model; preprocessing and feature code are bundled |
| `python main.py replay <run> --flagged-only` | Re-ask recorded decisions with the current prompts (billed) |
| `python main.py llm-test` | One real, billed call to check the endpoint |

Caps and defaults (12 experiments, 240 minutes, 20 RMB per task, wrap-up at 18 RMB) are in
[configs/settings.yaml](configs/settings.yaml); command-line flags override them.

</details>

<details>
<summary><b>What a run leaves behind</b></summary>

Every run writes `outputs/<run id>/`:

| File | Content |
| --- | --- |
| `events.jsonl` | Append-only audit log: every LLM call (reserved cost, real tokens, price, cost), review, fact check, decision with its reason, experiment, result and diagnostics |
| `summary.json`, `report.md` | Experiments, delivered model, test metrics, LLM usage |
| `final_model.joblib` | The delivered classifier with its preprocessing and feature code |
| `test_predictions.csv` | Test predictions with class probabilities |

LLM sampling is not seeded, so every run takes its own path; a saved model reproduces its predictions exactly. Only
the coupon model is stored in this repository (1 MB); the transformer and ResNet models are too large.

</details>

<details>
<summary><b>Extending</b></summary>

- **A new model family:** register it in [tools/algorithm_catalog.py](tools/algorithm_catalog.py) with its modality and
  parameter ranges, and implement it under `models/`. The planner reads the catalogue, so prompts need no change.
- **Another LLM:** add its price to [configs/model_prices.yaml](configs/model_prices.yaml), then set
  `SUPERAGENT_MODEL` and `SUPERAGENT_BASE_URL`.

</details>

<details>
<summary><b>Layout</b></summary>

```text
main.py      command-line entry point
agent/       LLM client with budget accounting, prompts, planner, controller (never imports tools/ or models/)
runtime/     data contract, runner (the only module that combines agent and engine), budget, logging, replay
tools/       data loading, profiling, catalogue, training, Optuna tuning, diagnostics, feature-code checks
models/      tree models, transformer fine-tuning, pretrained ResNet, soft-voting ensemble
configs/     run settings and model prices
examples/    task files, data and full run logs
tests/       pytest suite (synthetic data, simulated LLM provider)
docs/        project page and README assets
```

</details>

## ✦ Limitations

- One run per example. LLM sampling makes runs differ, and differences of about one standard error are noise.
- The catalogue is fixed: the agent tunes and combines what is registered but does not discover new architectures.
- With a strong LLM, an ample budget and a standard task, accuracy tends to sit on a plateau set by the data; the
  agent mainly changes how cheaply and robustly that plateau is reached.
