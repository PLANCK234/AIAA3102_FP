"""Build report.pdf (course deliverable) from the text below and the figures in docs/report/figures/.

Run from the repository root:
    python docs/report/figures.py
    python docs/report/build_report.py
Needs reportlab (documentation only, not a runtime dependency of the agent).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

ROOT = Path(__file__).resolve().parents[2]
FIG = Path(__file__).resolve().parent / "figures"
FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
for name, file in (("Body", "DejaVuSans.ttf"), ("Body-Bold", "DejaVuSans-Bold.ttf"),
                   ("Body-Italic", "DejaVuSans-Oblique.ttf"), ("Mono", "DejaVuSansMono.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / file)))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic",
                              boldItalic="Body-Bold")

INK, BLUE, MUTED, LINE = colors.HexColor("#1f2933"), colors.HexColor("#2f5f8f"), colors.HexColor("#616e7c"), \
    colors.HexColor("#cfd6de")
base = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("title", fontName="Body-Bold", fontSize=19, leading=24, textColor=INK, spaceAfter=6),
    "subtitle": ParagraphStyle("subtitle", fontName="Body", fontSize=11, leading=15, textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="Body-Bold", fontSize=13.5, leading=18, textColor=BLUE, spaceBefore=12,
                         spaceAfter=5),
    "h2": ParagraphStyle("h2", fontName="Body-Bold", fontSize=10.8, leading=14, textColor=INK, spaceBefore=8,
                         spaceAfter=3),
    "body": ParagraphStyle("body", fontName="Body", fontSize=9.2, leading=13.2, textColor=INK, spaceAfter=5),
    "bullet": ParagraphStyle("bullet", fontName="Body", fontSize=9.2, leading=13, textColor=INK, leftIndent=12,
                             bulletIndent=2, spaceAfter=2),
    "caption": ParagraphStyle("caption", fontName="Body-Italic", fontSize=8.2, leading=11, textColor=MUTED,
                              alignment=TA_CENTER, spaceBefore=3, spaceAfter=9),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=7.9, leading=10, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Body-Bold", fontSize=7.9, leading=10, textColor=INK),
    "abstract": ParagraphStyle("abstract", fontName="Body", fontSize=9.2, leading=13.2, textColor=INK,
                               leftIndent=14, rightIndent=14, spaceAfter=6),
}
story: list = []


def h1(text): story.append(Paragraph(text, S["h1"]))
def h2(text): story.append(Paragraph(text, S["h2"]))
def p(text): story.append(Paragraph(text, S["body"]))
def bullets(items): story.extend(Paragraph(i, S["bullet"], bulletText="•") for i in items)


def code(text):
    return f'<font face="Mono" size="8.2">{text}</font>'


def table(rows, widths, header=True, bold_last_col=None):
    data = [[Paragraph(str(c), S["cellb"] if (header and r == 0) else S["cell"]) for c in row]
            for r, row in enumerate(rows)]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
             ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")))
    t.setStyle(TableStyle(style))
    story.append(t)


def figure(name, width_cm, caption):
    img = Image(str(FIG / name))
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth, img.drawHeight = width_cm * cm, width_cm * cm * ratio
    story.append(KeepTogether([img, Paragraph(caption, S["caption"])]))


def page_decor(canvas, doc):
    canvas.saveState()
    canvas.setFont("Body", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.2 * cm, "AIAA 3102 Final Project — General Classification SuperAgent")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, str(doc.page))
    canvas.restoreState()


# ============================================================================ #
story.append(Spacer(1, 1.2 * cm))
story.append(Paragraph("A General Classification SuperAgent", S["title"]))
story.append(Paragraph("AIAA 3102 Final Project Report", S["subtitle"]))
story.append(Paragraph("Group members: ____________________ (fill in names and student IDs)", S["subtitle"]))
story.append(Paragraph("November 2026 · submitted SuperAgent version: git commit da000c6", S["subtitle"]))
story.append(Spacer(1, 0.5 * cm))
story.append(Paragraph(
    "<b>Abstract.</b> We built one autonomous agent that develops a classifier for an unseen tabular, text or "
    "image task without human input. An LLM planner (DeepSeek-V4-Pro) reads a profile of the training data and "
    "the full experiment history, writes a research review, and chooses one experiment at a time from a catalog "
    "of six model families; a deterministic ML engine trains, tunes (Optuna on training-set cross-validation), "
    "diagnoses and saves each candidate. The final model is chosen on the validation split with a "
    "one-standard-error rule and the test split is read exactly once. Every LLM call is reserved at its "
    "worst-case cost before it is sent and booked from the provider's token counts. On the two released tasks "
    "the submitted version reaches test accuracy <b>0.7718</b> (coupon acceptance, 8.98 RMB) and <b>0.7522</b> "
    "(headline click-through comparison, 8.56 RMB). Across seven development versions the test accuracy moved "
    "only within about one standard error, while the cost per task ranged from 3 to 19 RMB; the main gains of "
    "development were in decision quality, cost control and robustness rather than accuracy. We also ran the "
    "pipeline end to end on three public datasets (image, multiclass, single-column text) to check generality.",
    S["abstract"]))

# ---------------------------------------------------------------------------- #
h1("1. Problem and constraints")
p("The agent receives a task file that states only the modality (tabular, text or image), binary or multiclass, "
  "the metric and the data paths. From there it must analyse the data, choose methods, run experiments, learn "
  "from their results and select a final model on its own. The course rules shape the design:")
bullets([
    "One agent for all tasks; no branches on task or dataset names. The free-text " + code("description") +
    " field of a task file is dropped when the file is loaded and never reaches the agent.",
    "The test split is used only for the final evaluation, never for training, tuning or model selection.",
    "Agent LLMs are limited to Qwen / DeepSeek models released on or before 2026-10-21. Each task may spend at "
    "most 20 RMB at the official standard input/output token prices (no cache discounts).",
    "All calls, tokens, prices, costs, candidate experiments, results and key decisions are logged truthfully; "
    "results in this report come from complete autonomous runs of the same frozen version.",
])

# ---------------------------------------------------------------------------- #
h1("2. System design")
h2("2.1 Modules")
table([
    ["Part", "Directory", "Responsibility"],
    ["Agent", "agent/", "Prompts, LLM planner (review → feature-code check → decision), reply parsing and "
                        "validation, controller hard rules, rule-based fallback planner, metered LLM client."],
    ["ML engine", "tools/, models/", "Data loading (CSV/TSV, NPY, image folders), data profile, algorithm "
                                     "catalog, training, Optuna search, diagnostics, feature-code checks, "
                                     "save / reload / predict. No LLM calls; never reads the test split."],
    ["Runtime", "runtime/, main.py, configs/", "Run loop, budget manager, audit log (events.jsonl), model "
                                               "selection, final refit, test evaluation, reports, offline "
                                               "replay, command-line entry point."],
], [2.2, 3.3, 11.5])
figure("architecture.png", 15.0, "Figure 1. Modules and data flow. The agent never imports the ML engine and "
       "vice versa; runtime/runner.py is the only module that combines them, through the shared data contract "
       "in runtime/schemas.py.")
h2("2.2 One run, step by step")
bullets([
    "<b>Load and profile.</b> Only train and validation are read. The profile is computed on training rows: "
    "class balance, per-column type / missing rate / cardinality (tabular), text lengths and non-ASCII share "
    "(text), image sizes (image), and four example rows without labels so the LLM sees the value formats.",
    "<b>Catalog.</b> The algorithm catalog is filtered by modality and hardware and sent with parameter ranges.",
    "<b>Experiment loop.</b> Before each experiment the planner sees the task metadata, profile, catalog, every "
    "earlier experiment with its parameters, feature code, metrics, run time and diagnostics, the validation "
    "noise level, and the remaining experiments, time and budget. It returns one experiment or a stop. Failed "
    "training is recorded with its (path-redacted) error and fed back; the run continues.",
    "<b>Selection.</b> The highest validation score wins; if that is an ensemble and a single model is within "
    "one standard error, the single model is delivered (selecting the maximum of many runs on one validation "
    "set is optimistic, and ensembles chosen the same way are the most optimistic).",
    "<b>Final model.</b> scikit-learn models are refit on train + validation with the selected configuration. "
    "Deep models keep their validated weights: they are seed-sensitive and a blind refit can silently collapse.",
    "<b>Test.</b> The test split is loaded, predicted and scored once; " + code("test_predictions.csv") +
    ", " + code("final_model.joblib") + ", " + code("report.md") + " and " + code("summary.json") + " are written.",
])
h2("2.3 Algorithm catalog")
p("The catalog holds only families that are still competitive; linear classifiers, plain MLPs on tabular data, "
  "bag-of-words text models and small CNNs trained from scratch were removed after they repeatedly used up "
  "experiments without ever helping (Section 3.3). Every parameter has a range and default; the agent's output "
  "is validated against them and rejected with the error message if it is out of range.")
table([
    ["Modality", "Algorithm", "Notes"],
    ["Tabular", "hist_gradient_boosting, random_forest, extra_trees", "Preprocessing inside the pipeline, fit on "
     "training rows only; native categorical splits for boosting. All three support in-experiment Optuna search."],
    ["Text", "transformer_finetune (distilroberta-base, roberta-base, bert-base-multilingual-cased)",
     "Two text columns are encoded as a sentence pair; optional pair-swap augmentation (both orders, label "
     "flipped, both orders averaged at prediction). fp16 on GPU, best epoch kept, collapse detection."],
    ["Image", "pretrained_resnet (ResNet-18/50)", "ImageNet weights, optional frozen backbone, crop / flip "
     "augmentation chosen by the agent (flips are wrong for digits or text images)."],
    ["Any", "soft_voting_ensemble", "Averages saved validation probabilities of 2–5 earlier experiments."],
], [1.8, 5.6, 9.6])
h2("2.4 How the agent decides")
p("Each decision takes two LLM calls. A <b>research review</b> analyses the evidence (over- or under-fitting, "
  "weak classes and slices, which inputs matter, how far apart model families are, whether averaging helps), "
  "names the main bottleneck and proposes up to three candidate experiments spread over three exploration "
  "categories: data representation, model, and training method. Each review must back its claims with a "
  "<b>fact-check</b> list; the runner verifies that cited experiment ids exist and that quoted numbers appear in "
  "the cited experiment, the profile or the noise estimate, and marks unverifiable claims. Candidate feature "
  "code is executed on development data and its report (columns created, mutual information with the label on "
  "training rows) is attached. The <b>decision</b> call then compares the candidates critically and returns "
  "exactly one experiment as JSON. Review and decision notes are carried into later prompts.")
p("The prompt states a statistical discipline: differences below one validation standard error are noise; "
  "seed re-runs of a finished configuration are not experiments; after three experiments of the same category "
  "without a gain the next one must change category; after a training collapse the learning rate is lowered "
  "instead of repeating the run. It also carries general lessons distilled from earlier runs (Section 3.2).")
p("The <b>controller</b> enforces hard rules regardless of what the LLM says: it stops at the experiment, time "
  "and budget limits; it refuses to stop before any experiment has succeeded; invalid replies are returned "
  "with the parser's error message, and if a step still has no valid reply a deterministic rule-based planner "
  "decides that step. Replies are rejected for unknown algorithms, out-of-range parameters, duplicate "
  "experiments, invalid ensemble members or feature code that fails the static checks.")
h2("2.5 Feedback the agent receives")
bullets([
    "Train-versus-validation gap, per-class recall, confusion matrix and confidence of right and wrong predictions.",
    "Tabular: permutation importance and the category slices with the lowest accuracy. Text: the most "
    "confident mistakes (validation text). Deep models: per-epoch loss, gradient norm, validation score and "
    "prediction counts, so a collapse is visible.",
    "Agreement with the current best model and the validation score of averaging the two, so the agent can judge "
    "whether an ensemble is worth an experiment.",
    "For tuned models: cross-validation scores of the fixed and best trial, top trials and parameter importance.",
])
h2("2.6 LLM-written feature code and in-experiment tuning")
p("An experiment may carry a " + code("transform(df)") + " function written by the LLM. It is checked in three "
  "layers: a static AST check (no imports, file or serialisation APIs, dunder access, eval/exec), a trial run in "
  "an isolated subprocess with a time limit, and a <b>row-independence</b> check (transforming two halves "
  "separately must equal transforming the whole), which rejects statistics computed across rows and so any "
  "leakage between test rows. The code is stored in the model and applied identically to train, validation, "
  "test and new data.")
p("Tree models can carry a search space. Optuna (TPE sampler, median pruning) tunes it with stratified k-fold "
  "cross-validation on the <b>training split only</b>; the validation split never enters the search, so it "
  "remains a fair referee between experiments. One experiment therefore covers a whole tuning study.")
h2("2.7 Budget and audit")
p("The LLM client computes an upper bound on input tokens (UTF-8 bytes plus template margin, valid for "
  "byte-level BPE) and reserves the worst-case cost with the maximum output tokens before sending; a call that "
  "does not fit the remaining budget is never sent. After the reply, the provider's prompt and completion "
  "token counts are booked at the configured standard price. A call with unknown usage (timeout, missing usage "
  "field) is booked at its reserved upper bound, never as zero, and after three such calls the client blocks "
  "itself. Prices for DeepSeek-V4-Pro (released 2026-08-13) are the official peak prices (1.32 / 3.96 USD per "
  "million input / output tokens, converted at the 2026-10-21 central parity rate 6.7192), which can only "
  "overstate the cost of off-peak calls. Above an 18 RMB soft limit, or when the remaining budget cannot cover "
  "two worst-case calls, the agent skips reviews and wraps up. Every call start, usage record and decision is "
  "written to " + code("events.jsonl") + ". Replies are streamed so that long reasoning does not hit read "
  "timeouts; usage still comes from the final chunk.")
h2("2.8 Generality")
p("Nothing in the code refers to a task or dataset. The agent sees the declared modality, column statistics, "
  "examples and experiment feedback only. The prompts' lessons are phrased as general patterns and a unit test "
  "checks that they contain no dataset names. Data loaders accept CSV/TSV, NPY feature/label arrays and image "
  "folders; validation can be split from the training data when no validation file is given. 105 unit tests "
  "run on synthetic data with a simulated LLM provider.")

# ---------------------------------------------------------------------------- #
h1("3. Developing the agent")
h2("3.1 Problems found in early formal runs")
p("Each development version was evaluated with complete formal runs on the two released tasks. Reading the "
  "decision logs exposed recurring mistakes that accuracy numbers alone would not show:")
bullets([
    "<b>Noise chasing.</b> In one 14-experiment headline run, 7 experiments were seed re-runs of the same "
    "transformer configuration; across all runs, 0 of 19 seed re-runs beat the best by more than one standard "
    "error, and 0 of 34 pure training tweaks of a working model did.",
    "<b>Repeating a collapse.</b> After a fine-tune collapsed to chance, the next experiment repeated the same "
    "learning rate and collapsed again (about 36 minutes lost). Base-size transformers collapsed in 4 of 5 runs "
    "at learning rate ≥ 2e-5 against about 1 in 20 at 1e-5.",
    "<b>Optimistic selection.</b> Taking the maximum over dozens of experiments on a 940-row validation set "
    "gave validation 0.79 but test 0.76; ensembles chosen the same way were the most inflated.",
    "<b>Budget and network failures.</b> One run was hard-stopped at 18.87 RMB before its wrap-up decision; "
    "another lost three calls to 600-second read timeouts on long reasoning replies.",
])
h2("3.2 Countermeasures")
bullets([
    "Validation noise in the prompt, the one-standard-error selection rule, and early stopping / collapse "
    "detection for deep models.",
    "Exploration categories, change-type labels for every past experiment and the fact-check, adapted from the "
    "training-free parts of ML-Agent (exploration-enriched idea seeding and structured reflection).",
    "<b>General lessons</b> distilled from 14 formal runs and 187 experiments (seed re-runs, training tweaks, "
    "collapse rates, pair-swap for comparative text pairs, model-family gaps), stated as priors that current "
    "evidence overrides.",
    "Wrap-up threshold based on two worst-case calls; streamed replies; a wait before retrying failed calls.",
])
p("<b>Offline single-step replay.</b> A full formal run costs 5–20 RMB, too much for testing each prompt edit. "
  "The audit log contains everything the planner saw before each decision, so " + code("python main.py replay") +
  " rebuilds those decision states and asks only the decision step again with the current prompts (about "
  "0.5 RMB per state). An automatic checker labels known mistakes: seed or identical re-runs, a fourth "
  "experiment in a category without gain, and raising the sequence length beyond what the inputs need. Of 195 "
  "recorded decision states, 23 were flagged. Replaying the flagged states first showed two remaining seed "
  "re-runs justified as “collecting ensemble members”, which an exception in the prompt allowed; after "
  "removing the exception, all seven replayed states produced decisions without flags (for example lowering "
  "the learning rate after a collapse, or stopping instead of a fourth tweak). The two replays cost 9.13 RMB in "
  "total, about the price of one formal run.")
h2("3.3 Simplifications in the final version")
p("One research review per decision instead of two (each review covers all three exploration categories), and "
  "removal of model families that are generally outperformed (linear and MLP models on tabular data, TF-IDF "
  "text models, from-scratch CNNs): in the runs they were 3–10 points below the best family, never improved an "
  "ensemble by more than noise, and in one run took two of five experiment slots. The experiment cap was raised from 5 to 12 because runs with 5 experiments used "
  "only 3–4 RMB of the 20 RMB budget.")

# ---------------------------------------------------------------------------- #
h1("4. Experiments and results")
h2("4.1 Released tasks")
table([
    ["Task", "Modality", "Train / val / test", "Target", "Metric"],
    ["In-vehicle coupon recommendation", "Tabular, 21 categorical features (NPY)", "8117 / 2030 / 2537",
     "accept the coupon (binary, 57% positive)", "accuracy"],
    ["Headline click-through comparison", "Text pair (two headlines, CSV)", "8301 / 940 / 3232",
     "which of the two headlines had the higher CTR (binary, balanced)", "accuracy"],
], [3.6, 3.7, 2.6, 4.4, 1.7])
h2("4.2 Results of the submitted version")
p("Both tasks were run with " + code("python main.py run --task configs/tasks/&lt;task&gt;.yaml --mode formal") +
  " on commit da000c6 (at most 12 experiments, 240 minutes, 20 RMB), started together as independent processes "
  "on one machine with an RTX 5060 GPU, without any intervention.")
table([
    ["Task", "Exp.", "Selected model", "Val acc.", "Test acc.", "LLM cost", "Calls", "Time", "Run folder"],
    ["Coupon", "9", "gradient boosting + LLM feature code + Optuna search (#9)", "0.7650", "<b>0.7718</b>",
     "8.98 RMB", "21", "86 min", "outputs/20261121-120449-coupon-222314"],
    ["Headlines", "12", "roberta-base, pair-swap, text feature code (#7)", "0.7766", "<b>0.7522</b>", "8.56 RMB",
     "25", "136 min", "outputs/20261121-120449-headlines-2caf95"],
], [1.7, 1.0, 3.4, 1.3, 1.5, 1.4, 1.1, 1.3, 4.2])
story.append(Spacer(1, 6))
figure("trajectories.png", 16.5, "Figure 2. Validation accuracy of every experiment in the two final runs. The "
       "grey band is one validation standard error below the best result; the circled point was delivered.")
p("<b>Coupon.</b> The agent started with gradient boosting, added LLM-written feature code and Optuna searches, "
  "and tried random forest and extra trees. From experiment 3 on, the gradient-boosting variants stayed within "
  "one standard error (0.0094) of each other. After experiment 9 it stopped on its own with "
  "“no plausible improvement above noise”, leaving three experiments unused.")
p("<b>Headlines.</b> The first fine-tune ran without pair-swap and collapsed to 0.522. The agent read the "
  "collapse from the per-epoch diagnostics, judged that the two headlines are near-paraphrases whose label "
  "compares them, switched pair-swap on and moved to roberta-base: 0.767 in experiment 2. A multilingual model "
  "(0.709) was rejected; later experiments tried training changes and text feature code, between 0.743 and "
  "0.777, with one further collapse (experiment 10). The selected experiment 7 reached validation 0.7766 but "
  "test 0.7522 — the expected optimism of picking the best of several close variants on 940 validation rows.")
p("Neither run used a seed re-run, and the only reasoning reply truncated at the output-token limit was "
  "retried successfully; no call had unknown usage.")
h2("4.3 Development versions")
figure("versions.png", 16.5, "Figure 3. Test accuracy (±1 standard error of the test set) and LLM cost of one "
       "formal run per development version. Missing points: the task was not run with that version (headlines, "
       "v2) or the run was interrupted (coupon, v5).")
table([
    ["Version", "Change", "Coupon test / RMB", "Headlines test / RMB"],
    ["v1", "One LLM call per step, up to 50 experiments", "0.7828 / 11.54", "0.7645 / 10.41"],
    ["v2", "Research reviews before each decision, diagnostics, LLM feature code; 5 experiments", "0.7765 / 4.09",
     "—"],
    ["v3", "Optuna search inside an experiment; up to 15 experiments", "0.7718 / 18.87", "0.7550 / 17.09"],
    ["v4", "1-SE selection, validation noise and statistical discipline in the prompt, wrap-up threshold, "
           "collapse detection; 7 experiments", "0.7714 / 13.75", "0.7525 / 8.95"],
    ["v5", "Exploration categories, fact check, fp16 overflow fix; 7 experiments", "interrupted",
     "0.7525 / 9.41"],
    ["v6", "Streaming client, general lessons, replay-tested prompts; 5 experiments", "0.7710 / 5.83",
     "0.7556 / 4.62"],
    ["v7", "One review per decision, outdated model families removed; 5 experiments", "0.7639 / 4.00",
     "0.7540 / 3.18"],
    ["v8 (submitted)", "Experiment cap 12", "<b>0.7718 / 8.98</b>", "<b>0.7522 / 8.56</b>"],
], [2.2, 8.6, 3.0, 3.2])
story.append(Spacer(1, 6))
p("The table shows one formal run per version; Appendix B lists every formal run, including repeated, failed and "
  "interrupted ones. The test splits have 2537 and 3232 rows, so one standard error of accuracy is about 0.008. "
  "All versions lie within roughly one to two standard errors of each other, and one run per version cannot "
  "rank them. "
  "The highest test scores came from the first version, which spent 41–50 experiments; we did not keep it "
  "because its validation scores were the most inflated (headlines: validation 0.7957, test 0.7645) and its "
  "decisions were the least explainable. What changed clearly over development is the process: cost per task "
  "fell from up to 18.9 RMB to 3–9 RMB, seed re-runs and repeated collapses disappeared from the logs, and the "
  "agent now stops when further experiments are within noise.")
h2("4.4 Generality check on public data")
p("To cover cases the released tasks do not (images, multiclass, a single text column, a metric other than "
  "accuracy), we ran the full pipeline — profile, experiments, selection, refit, one test evaluation, and "
  + code("main.py predict") + " on the saved model — on subsets of three public datasets with the rule-based "
  "planner (no LLM cost). These are pipeline checks, not course results.")
table([
    ["Dataset (public subset)", "Modality / classes / metric", "Exp.", "Selected", "Test"],
    ["Covertype, 6000 / 2000 / 3000 rows", "tabular, 7 classes, macro F1", "5", "soft-voting ensemble",
     "macro F1 0.668"],
    ["20 Newsgroups, 5 topics, 2000 / 600 / 1200", "single text column, 5 classes, macro F1", "4", "roberta-base",
     "macro F1 0.891"],
    ["CIFAR-10, 3000 / 1000 / 2000 images", "image, 10 classes, accuracy", "3", "ResNet-18 fine-tune",
     "accuracy 0.878"],
], [4.6, 4.6, 1.9, 3.2, 2.7])

# ---------------------------------------------------------------------------- #
h1("5. Limitations")
bullets([
    "<b>Sequence length.</b> The data profile reports text lengths in characters, not tokens. In both final "
    "headline runs the agent raised max_length although 128 tokens already held both headlines, producing an "
    "experiment identical in every epoch to an earlier one. Reporting tokenised lengths would remove this waste.",
    "<b>First experiment on text pairs.</b> The catalog advises enabling pair-swap only when swapping the inputs "
    "reverses the label; the agent cannot read the task description, so it started without pair-swap and "
    "collapsed once before inferring the relation from the data.",
    "<b>Validation optimism.</b> With small validation sets and several close variants, the selected validation "
    "score overstates the test score (headlines: 0.777 vs 0.752). The one-standard-error rule only guards the "
    "ensemble-versus-single-model choice.",
    "<b>Lessons come from the released tasks.</b> They are phrased as general rules and contain no dataset "
    "names, but they were counted on runs of the two released tasks and may fit those tasks better than an "
    "unseen one.",
    "<b>Few models per modality.</b> Text relies on transformer fine-tuning and images on a pretrained ResNet. "
    "Without a GPU these run slowly on CPU, and they need the pretrained weights (cached locally for "
    "distilroberta, roberta-base, multilingual BERT and ResNet-18).",
    "<b>Image and multiclass tasks</b> were validated only with the rule-based planner on public data, not with "
    "the LLM planner.",
    "<b>Variance.</b> LLM decisions are not deterministic and each version was run once per task, so version "
    "differences below about two standard errors are not conclusive.",
    "<b>Price evidence.</b> The official price page shows current prices; we use the peak price for every call, "
    "which can only overstate the recorded cost.",
])

# ---------------------------------------------------------------------------- #
h1("6. Reproducibility and deliverables")
table([
    ["Item", "Where"],
    ["Entry point", code("python main.py run --task configs/tasks/coupon.yaml --mode formal") + " (also "
     + code("predict") + ", " + code("smoke") + ", " + code("replay") + "); README.md documents setup"],
    ["Environment", "Python 3.11, requirements.txt; API key only from the environment variable "
     + code("SUPERAGENT_API_KEY")],
    ["Final models and results", "outputs/&lt;run&gt;/final_model.joblib, test_predictions.csv, summary.json, report.md"],
    ["Execution logs", "outputs/&lt;run&gt;/events.jsonl: every LLM call (reserved cost, tokens, price, cost), "
     "review, decision, experiment result and diagnostic"],
    ["Prices", "configs/model_prices.yaml (source URL, release date, exchange rate, verified flag)"],
    ["Tests", code("python -m pytest -q") + ": 105 tests on synthetic data with a simulated LLM provider"],
    ["Interrupted runs", "Folders ending in -ABORTED-&lt;reason&gt; are kept for transparency and excluded from "
     "results (price update, truncation fix, console encoding, session ended)"],
], [3.6, 13.4])
p("Re-running a task gives a different LLM trajectory, because DeepSeek-V4-Pro decisions are sampled; model "
  "training itself is seeded. A saved model reproduces its predictions exactly through "
  + code("python main.py predict") + ".")

# ---------------------------------------------------------------------------- #
h1("Appendix A. AI tool usage statement")
p("We used an AI coding assistant (Claude Code) during development for discussing the system design, writing "
  "and refactoring code and tests, debugging, analysing run logs, and drafting documentation and this report. "
  "The team reviewed the changes and is responsible for the submitted code and text. The AI assistant was not "
  "part of the formal runs: all reported results were produced by the SuperAgent itself, whose only LLM is "
  "DeepSeek-V4-Pro through the metered client described in Section 2.7, and no person or external AI tool "
  "chose experiments or models during those runs.")

h1("Appendix B. All formal runs")
p("Every run with the LLM planner and test evaluation in " + code("outputs/") + ", in chronological order. "
  "“Exp.” is experiments run / cap. Only v8 results are claimed as the submitted results.")
RUNS = [
    ["20261116-080934 coupon", "early (4096 output tokens)", "1 / 12", "—", "0.02", "aborted: price file update"],
    ["20261116-081213 coupon", "early", "2 / 12", "0.7812", "0.08", "LLM call failed; controller stopped"],
    ["20261116-081641 headlines", "early", "12 / 12", "0.7129", "1.37", ""],
    ["20261116-083925 coupon", "early", "11 / 12", "0.7781", "1.46", ""],
    ["20261116-091200 coupon", "v1", "50 / 50", "0.7828", "11.54", ""],
    ["20261116-091200 headlines", "v1", "41 / 50", "0.7645", "10.41", "240-minute limit reached"],
    ["20261116-112321 coupon", "v2", "2 / 5", "—", "4.24", "aborted: output truncation fix"],
    ["20261116-122007 coupon", "v2", "2 / 5", "—", "1.43", "aborted: console encoding crash"],
    ["20261116-123024 coupon", "v2", "5 / 5", "0.7765", "4.09", ""],
    ["20261116-144759 coupon", "v3", "13 / 15", "0.7718", "18.87", "hard-stopped by budget before wrap-up"],
    ["20261116-144801 headlines", "v3", "14 / 15", "0.7550", "17.09", "7 seed re-runs"],
    ["20261116-231837 coupon", "v4", "7 / 7", "0.7714", "13.75", ""],
    ["20261116-231839 headlines", "v4", "7 / 7", "0.7525", "8.95", ""],
    ["20261118-171003 coupon", "v4 + ML-engine patch", "7 / 7", "0.7797", "9.23", ""],
    ["20261118-171005 headlines", "v4 + ML-engine patch", "7 / 7", "0.6999", "6.87",
     "bug: 3 transformer runs failed on fp16 overflow (fixed in v5)"],
    ["20261120-061907 coupon", "v5", "4 / 7", "0.7627", "7.82", "3 read timeouts blocked the LLM client"],
    ["20261120-061908 headlines", "v5", "7 / 7", "0.7525", "9.41", ""],
    ["20261121-050450 coupon", "v6", "3 / 5", "—", "3.89", "aborted: launching session ended"],
    ["20261121-050450 headlines", "v6", "3 / 5", "—", "2.96", "aborted: launching session ended"],
    ["20261121-073934 coupon", "v6", "5 / 5", "0.7710", "5.83", ""],
    ["20261121-073934 headlines", "v6", "5 / 5", "0.7556", "4.62", ""],
    ["20261121-101158 coupon", "v7", "5 / 5", "0.7639", "4.00", ""],
    ["20261121-101158 headlines", "v7", "5 / 5", "0.7540", "3.18", ""],
    ["20261121-120449 coupon", "<b>v8 (submitted)</b>", "9 / 12", "<b>0.7718</b>", "8.98", "agent stopped: no "
     "plausible gain above noise"],
    ["20261121-120449 headlines", "<b>v8 (submitted)</b>", "12 / 12", "<b>0.7522</b>", "8.56", ""],
]
table([["Run", "Version", "Exp.", "Test acc.", "RMB", "Note"], *RUNS], [4.2, 3.2, 1.4, 1.5, 1.2, 5.5])


def main():
    out = ROOT / "report.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                            bottomMargin=1.9 * cm, title="A General Classification SuperAgent",
                            author="AIAA 3102 project group", subject="AIAA 3102 Final Project Report")
    doc.build(story, onFirstPage=page_decor, onLaterPages=page_decor)
    print("wrote", out)


if __name__ == "__main__":
    main()
