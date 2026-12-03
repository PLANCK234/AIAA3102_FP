# SuperAgent

**An LLM-planned AutoML agent for classification.** Give it a task file and data — tables, text or images, binary or
multiclass — and it profiles the data, plans its own experiments, trains and tunes models, picks one and evaluates it
once on the test split. No human in the loop, a hard cap on LLM spend, and a complete audit log of every decision.

- **Project page:** <https://planck234.github.io/superagent-automl/site/>

```text
            ┌─────────────────────────────────────────────────┐
            │  AGENT  (agent/)          proposes, never acts  │◄──► LLM (metered)
            │  review ─► fact check ─► code check ─► decide   │
            └───────────────┬────────────────────▲────────────┘
                one checked │ experiment         │ state + evidence
            ┌───────────────▼────────────────────┴────────────┐
            │  RUNNER (runtime/)   validates, caps, logs,     │◄── test split
            │  the only module that sees both sides           │    (read once)
            └───────────────┬────────────────────▲────────────┘
                        run │                    │ results + diagnostics
            ┌───────────────▼────────────────────┴────────────┐
            │  ENGINE (tools/, models/)   trains, never calls │
            │  profile · train · tune · diagnose · predict    │
            └─────────────────────────────────────────────────┘
```

## Why

AutoML libraries search a fixed space blindly; asking an LLM to "train a model" gives it too much rope. SuperAgent
sits in between: the LLM does the reasoning (what is the bottleneck, which change is worth an experiment, when to
stop) and nothing else. Every proposal is checked before it runs, every number the LLM quotes must exist in the
logs, and every token is paid for before it is sent.

## How it works

**Three parts with hard boundaries.**

| Part | Does | Never |
| --- | --- | --- |
| Agent (`agent/`) | Reviews the evidence, names the bottleneck, proposes up to three candidates and chooses exactly one experiment, with its reasoning | Trains a model, reads a file, writes a prediction |
| Runner (`runtime/`) | Runs the loop, validates every proposal, enforces experiment / time / budget caps, logs every event, selects and delivers the model | Lets the LLM touch the test split |
| Engine (`tools/`, `models/`) | Profiles data, trains, tunes with Optuna, diagnoses, predicts | Calls an LLM |

**One experiment, step by step.**

1. **Review** — the LLM sees a JSON state: task metadata, a data profile (types, missing rates, cardinalities, text
   lengths, image sizes, a few unlabeled rows), the model catalogue with parameter ranges, every past experiment with
   its diagnostics, the validation noise level and the remaining experiments, time and budget.
2. **Fact check** — every claim must cite an experiment or the data profile; the runner checks that each quoted number
   actually appears there and marks the claim unverified otherwise.
3. **Code check** — optional LLM-written feature code (`transform(df)`) must pass a static check, run in an isolated
   subprocess under a time limit, and be *row-independent* (transforming two halves equals transforming the whole),
   which rules out leakage across rows.
4. **Decide** — exactly one experiment as JSON, or stop. Unknown algorithms, out-of-range parameters, duplicates and
   unsafe code are returned with the error for a retry; a rule-based planner takes over a step whose replies stay
   invalid.
5. **Train and diagnose** — fit gap, per-class recall, weak slices, collapse detection and the value of averaging
   with the current best come back as evidence for the next review.

When the loop ends (the agent stops, or a cap is reached) the runner selects the best validation score, prefers a
single model within one standard error of an ensemble, refits tree models on train + validation, and opens the
test split exactly once.

**Budget.** Before each call the client bounds the input tokens from the prompt's UTF-8 length and reserves the
worst case (input bound + maximum output) against the remaining budget; the call is refused if it does not fit.
Afterwards the provider's real token counts are booked. Calls with unknown usage are booked at their reserved
upper bound, so the logged cost can only overstate. Prices live in [configs/model_prices.yaml](configs/model_prices.yaml)
(standard peak prices, no cache discounts).

**Catalogue.**

| Modality | Models |
| --- | --- |
| Tabular | Histogram gradient boosting (native categorical splits), random forest, extra trees — each with optional Optuna search (TPE, median pruning) on training folds only |
| Text | Fine-tuned DistilRoBERTa, RoBERTa-base, multilingual BERT; text pairs are encoded as pairs, optionally with *pair-swap* augmentation (swap the two texts, flip the label) |
| Image | ImageNet-pretrained ResNet-18 / ResNet-50, fine-tuned, with crop/flip augmentation |
| Any | Soft-voting ensemble over saved validation probabilities |

## Examples

Each folder under [examples/](examples) holds a task file, the data (or a script that downloads it) and the complete
log of one unattended run with DeepSeek-V4-Pro as the planner.

| Example | Task | Test accuracy | Validation | Experiments | LLM cost | Time |
| --- | --- | --- | --- | --- | --- | --- |
| [flowers102](examples/flowers102) | 102-class flower images, 10 training images per class | **0.9351** | 0.9520 | 5, agent stopped | 6.24 RMB | 63 min |
| [coupon](examples/coupon) | Tabular, binary: will a driver accept a coupon? | **0.7718** | 0.7650 | 9 of 12, agent stopped | 8.98 RMB | 86 min |
| [headlines](examples/headlines) | Text pairs, binary: which headline got more clicks? | **0.7522** | 0.7766 | 12 of 12 | 8.56 RMB | 136 min |

**Flowers102** is the most instructive run. The agent started with ResNet-18 at 224 px (0.909), noticed from the
data profile that the images are about 667×500 so 224 px throws detail away, moved to 320 px (0.934, about three
standard errors better), tried the deeper ResNet-50 (0.944), averaged the two because they disagreed on 7% of images
(0.952), saw a lower-learning-rate retry fail, and stopped on its own: *"catalog exhausted and no ensemble gain above
noise."*

**Coupon and headlines** are small binary tasks and frankly easy: on the tabular one, tuned tree ensembles are hard
to beat and a rule-based run without any LLM reaches similar accuracy. They are useful as reliability checks. The
headline run is the interesting one: its first fine-tune scored like a coin flip, the agent read its most confident
mistakes, realised the label compares two headlines so swapping them should flip it, and the next experiment
(RoBERTa with pair-swap augmentation) reached 0.767 in one step.

To rerun an example:

```bash
python main.py run --task examples/coupon/task.yaml --mode formal
python examples/flowers102/prepare_data.py examples/flowers102/data   # downloads the images first
python main.py run --task examples/flowers102/task.yaml --mode formal
```

LLM sampling is not seeded, so a new run takes its own path; saved models reproduce their predictions exactly. Only
the coupon model is stored here (1 MB); the transformer and ResNet models are too large for the repository.

## Quick start

```bash
# Python 3.11; a CUDA build of PyTorch is recommended for text and image tasks
pip install -r requirements.txt
python -m pytest -q          # offline test suite: synthetic data, simulated LLM
python main.py smoke         # the whole pipeline on synthetic data, no LLM
```

The LLM key is read from the environment only, never from a file:

```bash
export SUPERAGENT_API_KEY=<your key>          # PowerShell: $env:SUPERAGENT_API_KEY = "<your key>"
export SUPERAGENT_MODEL=DeepSeek-V4-Pro        # optional, default in configs/settings.yaml
export SUPERAGENT_BASE_URL=https://api.deepseek.com   # optional, any OpenAI-compatible endpoint
```

## Your own task

Copy [examples/TEMPLATE.yaml](examples/TEMPLATE.yaml) next to your data and fill in modality, task type, metric, label
column and paths (CSV, TSV, NPY arrays or an image folder `root/<class>/<image>`). The free-text `description` is
dropped on loading, so the agent never sees a task or dataset name and cannot recall a canned solution.

| Command | What it does |
| --- | --- |
| `python main.py run --task <task.yaml> --mode formal` | LLM planning, selection on validation, one test evaluation |
| `python main.py run --task <task.yaml>` | Development run with the rule-based planner: no LLM, no test split |
| `python main.py predict --model <run>/final_model.joblib --data <file> --output pred.csv` | Predict with a saved model; preprocessing and feature code are bundled |
| `python main.py replay <run> --flagged-only` | Re-ask recorded decisions with the current prompts (billed) |
| `python main.py llm-test` | One real, billed call to check the endpoint |

Caps and defaults (12 experiments, 240 minutes, 20 RMB per task, soft wrap-up at 18 RMB) are in
[configs/settings.yaml](configs/settings.yaml); command-line flags override them.

## What a run leaves behind

Every run writes `outputs/<run id>/`:

| File | Content |
| --- | --- |
| `events.jsonl` | Append-only audit log: every LLM call (reserved cost, real tokens, price, cost), review, fact check, decision with its reason, experiment, result and diagnostics |
| `summary.json`, `report.md` | Experiments, delivered model, test metrics, LLM usage |
| `final_model.joblib` | The delivered classifier with its preprocessing and feature code |
| `test_predictions.csv` | Test predictions with class probabilities |

## Extending

- **A new model family:** register it in [tools/algorithm_catalog.py](tools/algorithm_catalog.py) with its modality and
  parameter ranges, and implement it under `models/`. The planner reads the catalogue, so no prompt changes are needed.
- **Another LLM:** add its price to [configs/model_prices.yaml](configs/model_prices.yaml) and set `SUPERAGENT_MODEL`
  and `SUPERAGENT_BASE_URL`.

## Layout

```text
main.py      command-line entry point
agent/       LLM client with budget accounting, prompts, planner, controller (never imports tools/ or models/)
runtime/     data contract, runner (the only module that combines agent and engine), budget, logging, replay
tools/       data loading, profiling, catalogue, training, Optuna tuning, diagnostics, feature-code checks
models/      tree models, transformer fine-tuning, pretrained ResNet, soft-voting ensemble
configs/     run settings and model prices
examples/    task files, data and full run logs
tests/       pytest suite (synthetic data, simulated LLM provider)
docs/site/   project page
```

## Limitations

- One run per example; LLM sampling makes runs differ, and differences of about one standard error are noise.
- The catalogue is fixed: the agent tunes and combines what is registered but does not discover new architectures.
- With a strong LLM, an ample budget and a standard task, accuracy tends to sit on a plateau set by the data; the
  agent mainly changes how cheaply and robustly that plateau is reached.
