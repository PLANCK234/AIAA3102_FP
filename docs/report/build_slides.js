// Build the final-presentation deck (docs/report/SuperAgent_presentation.pptx).
// Needs pptxgenjs, react, react-dom, react-icons and sharp (documentation only, not agent dependencies):
//   NODE_PATH=<dir>/node_modules node docs/report/build_slides.js
// Numbers come from the formal runs listed in report.pdf (appendix B); the architecture figure is the
// report's figure 1 (docs/report/figures/architecture.png).

const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

const SKILL_THEME = process.env.APPLY_THEME_JS;
const OUT = path.join(__dirname, "SuperAgent_presentation.pptx");
const FIG = path.join(__dirname, "figures");

const THEME = {
  name: "SuperAgent",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2631", lt1: "FFFFFF", dk2: "0E3B43", lt2: "EEF4F5",
    accent1: "0F7C8C", accent2: "E36414", accent3: "3E8E5E", accent4: "C0392B",
    accent5: "6C7A89", accent6: "F2B134", hlink: "0F7C8C", folHlink: "5F6B7A",
  },
};
const HEX = THEME.colors;

async function icon(Comp, hex, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size: String(size) }));
  const png = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "A General Classification SuperAgent";
  pres.subject = "AIAA 3102 Final Presentation";
  pres.author = "AIAA 3102 project group";
  const C = pres.SchemeColor;
  const W = 13.333;

  // ------------------------------------------------------------------ layouts
  pres.defineSlideMaster({
    title: "Title", background: { color: HEX.dk2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.5, fontSize: 44,
        bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom", align: "left", margin: 0 },
        text: "Title" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.9, w: 11.7, h: 1.6, fontSize: 18,
        color: C.background2, valign: "top", margin: 0 }, text: "Subtitle" } },
    ],
  });
  pres.defineSlideMaster({
    title: "Section", background: { color: HEX.dk2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.6, w: 11.7, h: 1.2, fontSize: 40,
        bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom", align: "left", margin: 0 },
        text: "Section" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.95, w: 11.7, h: 1.0, fontSize: 18,
        color: C.background2, valign: "top", margin: 0 }, text: "" } },
    ],
    slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 10, color: C.background2, align: "right" },
  });
  pres.defineSlideMaster({
    title: "Content", background: { color: HEX.lt1 },
    margin: [0.5, 0.6, 0.6, 0.6],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 32,
        bold: true, color: C.text2, fontFace: THEME.headFontFace, valign: "middle", align: "left", margin: 0 }, text: "Title" } },
      { text: { text: "AIAA 3102 · General Classification SuperAgent", options: { x: 0.6, y: 6.98, w: 6, h: 0.3,
        fontSize: 10, color: C.accent5, margin: 0 } } },
    ],
    slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 10, color: C.accent5, align: "right" },
  });

  const shadow = () => ({ type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 });
  function card(slide, x, y, w, h, name, fill = C.background2) {
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill },
      line: { type: "none" }, shadow: shadow(), objectName: name });
  }
  function text(slide, value, opts) {
    slide.addText(value, { isTextBox: true, margin: 0, fontSize: 15, color: C.text1, valign: "top", ...opts });
  }
  async function iconCircle(slide, Comp, x, y, d, fill, name) {
    slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" },
      objectName: name + " circle" });
    slide.addImage({ data: await icon(Comp, "FFFFFF"), x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52,
      objectName: name + " icon", altText: name });
  }
  const content = (section) => pres.addSlide({ masterName: "Content", sectionTitle: section });

  // ------------------------------------------------------------------ 1 title
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "Title", sectionTitle: "Opening" });
  s.addText("A General Classification SuperAgent", { placeholder: "title" });
  s.addText([
    { text: "AIAA 3102 Final Project", options: { breakLine: true } },
    { text: "One autonomous agent for unseen tabular, text and image classification tasks",
      options: { breakLine: true } },
    { text: "Group members: ____________________", options: { fontSize: 14 } },
  ], { placeholder: "body" });
  s.addNotes("Introduce the team. One sentence: we built a single agent that takes an unseen classification task, " +
    "runs its own experiments with an LLM planner, and delivers a model, under a 20 RMB LLM budget per task, with " +
    "no human in the loop.");

  // ------------------------------------------------------------------ 2 the task
  s = content("Opening");
  s.addText("The job: build a classifier with nobody steering", { placeholder: "title" });
  const rules = [
    [fa.FaRandom, "Any task", "Tabular, text or image; binary or multiclass. The agent sees modality, metric and data — never the task name."],
    [fa.FaUserSlash, "No human decisions", "The agent picks experiments and the final model itself, in one complete run."],
    [fa.FaLock, "Test used once", "Training, tuning and selection use train and validation only; test is scored once at the end."],
    [fa.FaCoins, "20 RMB per task", "Qwen / DeepSeek released by 2026-10-21, official token prices, every call logged."],
  ];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + i * 3.08, y = 1.65;
    card(s, x, y, 2.85, 4.6, "rule card " + (i + 1));
    await iconCircle(s, rules[i][0], x + 0.3, y + 0.35, 0.85, i === 3 ? C.accent2 : C.accent1, rules[i][1]);
    text(s, rules[i][1], { x: x + 0.3, y: y + 1.45, w: 2.3, h: 0.75, fontSize: 18, bold: true, color: C.text2,
      fontFace: THEME.headFontFace });
    text(s, rules[i][2], { x: x + 0.3, y: y + 2.35, w: 2.3, h: 2.1, fontSize: 14 });
  }
  s.addNotes("These four rules drive every design decision. In particular the agent never receives the task " +
    "description, and the test split is read exactly once after the model is chosen.");

  // ------------------------------------------------------------------ 3 results up front
  s = content("Opening");
  s.addText("Submitted version: results on the released tasks", { placeholder: "title" });
  const stats = [
    ["0.7718", "test accuracy", "Coupon acceptance (tabular)", "gradient boosting + LLM feature code + Optuna · 9 experiments · 8.98 RMB"],
    ["0.7522", "test accuracy", "Headline CTR comparison (text pair)", "roberta-base with pair-swap · 12 experiments · 8.56 RMB"],
  ];
  for (let i = 0; i < 2; i++) {
    const x = 0.6 + i * 6.15;
    card(s, x, 1.6, 5.9, 3.3, "result card " + (i + 1));
    text(s, stats[i][2], { x: x + 0.4, y: 1.85, w: 5.1, h: 0.45, fontSize: 18, bold: true, color: C.text2,
      fontFace: THEME.headFontFace });
    text(s, stats[i][0], { x: x + 0.4, y: 2.4, w: 5.1, h: 1.2, fontSize: 66, bold: true, color: C.accent1,
      fontFace: THEME.headFontFace, valign: "middle" });
    text(s, stats[i][1], { x: x + 0.4, y: 3.6, w: 5.1, h: 0.35, fontSize: 14, color: C.accent5 });
    text(s, stats[i][3], { x: x + 0.4, y: 4.05, w: 5.1, h: 0.7, fontSize: 14 });
  }
  const facts = [["0", "human interventions"], ["0", "seed re-runs"], ["≈ 0.008", "test standard error"],
                 ["< 9 RMB", "LLM cost per task"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + i * 3.08;
    text(s, facts[i][0], { x, y: 5.2, w: 2.9, h: 0.7, fontSize: 32, bold: true, color: C.accent2,
      fontFace: THEME.headFontFace });
    text(s, facts[i][1], { x, y: 5.9, w: 2.9, h: 0.4, fontSize: 14, color: C.accent5 });
  }
  s.addNotes("Lead with the numbers. Both runs were fully autonomous on the frozen version (commit da000c6). " +
    "One standard error on these test sets is about 0.008, so differences smaller than that are noise — we come " +
    "back to this when comparing versions.");

  // ------------------------------------------------------------------ 4 section: design
  pres.addSection({ title: "System design" });
  s = pres.addSlide({ masterName: "Section", sectionTitle: "System design" });
  s.addText("System design", { placeholder: "title" });
  s.addText("An LLM decides; a deterministic ML engine executes; the runtime keeps both honest", { placeholder: "body" });

  // ------------------------------------------------------------------ 5 architecture
  s = content("System design");
  s.addText("Three parts with a strict boundary", { placeholder: "title" });
  s.addImage({ path: path.join(FIG, "architecture.png"), x: 0.6, y: 1.35, w: 8.1, h: 8.1 * 900 / 1573,
    objectName: "architecture diagram", altText: "Architecture: task, ML engine, agent, runtime, LLM client, deliverables" });
  const parts = [
    ["Agent", "agent/", "Reviews evidence, proposes and picks ONE experiment, never trains."],
    ["ML engine", "tools/ + models/", "Profiles data, trains, tunes, diagnoses. No LLM, never reads test."],
    ["Runtime", "runtime/runner.py", "Only module that imports both sides; selection, refit, test, audit."],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.45 + i * 1.75;
    card(s, 9.05, y, 3.65, 1.55, "part card " + (i + 1));
    text(s, [{ text: parts[i][0] + "  ", options: { bold: true, color: C.text2, fontSize: 16 } },
             { text: parts[i][1], options: { color: C.accent1, fontSize: 13 } }],
         { x: 9.3, y: y + 0.15, w: 3.2, h: 0.4 });
    text(s, parts[i][2], { x: 9.3, y: y + 0.6, w: 3.2, h: 0.85, fontSize: 14 });
  }
  s.addNotes("The agent package never imports the ML code and vice versa; they talk only through the data " +
    "contract in runtime/schemas.py. This keeps the ML engine testable without an LLM and stops the agent from " +
    "touching data directly.");

  // ------------------------------------------------------------------ 6 one run
  s = content("System design");
  s.addText("One run, from task file to predictions", { placeholder: "title" });
  const steps = [
    [fa.FaDatabase, "Profile", "Train rows only: types, missing, cardinality, text lengths, image sizes, 4 example rows"],
    [fa.FaListUl, "Catalog", "6 competitive families filtered by modality and GPU, with parameter ranges"],
    [fa.FaSyncAlt, "Experiment loop", "Agent proposes one experiment; engine trains, tunes, diagnoses; result fed back"],
    [fa.FaBalanceScale, "Select", "Best validation score; single model if within 1 SE of an ensemble"],
    [fa.FaRedo, "Final model", "Refit sklearn models on train+val; deep models keep validated weights"],
    [fa.FaFlagCheckered, "Test once", "Predict and score the test split a single time; write report and log"],
  ];
  for (let i = 0; i < 6; i++) {
    const x = 0.6 + i * 2.05, y = 1.7;
    await iconCircle(s, steps[i][0], x + 0.55, y, 0.85, i === 2 ? C.accent2 : C.accent1, steps[i][1]);
    if (i < 5) s.addShape(pres.shapes.LINE, { x: x + 1.5, y: y + 0.42, w: 1.0, h: 0, line: { color: HEX.accent5,
      width: 1.25, endArrowType: "triangle" }, objectName: "flow arrow " + (i + 1) });
    text(s, `${i + 1}. ${steps[i][1]}`, { x, y: y + 1.1, w: 1.95, h: 0.45, fontSize: 16, bold: true,
      color: C.text2, align: "center", fontFace: THEME.headFontFace });
    text(s, steps[i][2], { x: x + 0.05, y: y + 1.6, w: 1.85, h: 2.0, fontSize: 13, align: "center" });
  }
  card(s, 0.6, 4.95, 12.1, 1.0, "loop limits card", C.background2);
  text(s, [{ text: "Loop limits: ", options: { bold: true, color: C.text2 } },
           { text: "12 experiments · 240 minutes · 20 RMB hard cap (wrap-up from 18 RMB) · failed training is logged and fed back, the run continues" }],
       { x: 0.9, y: 5.2, w: 11.5, h: 0.5, fontSize: 15, valign: "middle" });
  s.addNotes("Walk through the six steps. Stress that profiling and all selection use only training and " +
    "validation rows; the test split appears only in step six.");

  // ------------------------------------------------------------------ 7 how it decides
  s = content("System design");
  s.addText("Each decision: review, verify, then choose one experiment", { placeholder: "title" });
  const phases = [
    [fa.FaSearch, "Research review", "Analyses over/under-fitting, weak classes and slices, model gaps; names the bottleneck; proposes ≤ 3 candidates across data / model / training."],
    [fa.FaCheckDouble, "Fact check + code check", "Cited experiment ids and quoted numbers are verified against the state; LLM feature code is executed and its mutual information reported."],
    [fa.FaBullseye, "Decision", "Compares candidates critically and returns exactly one experiment as JSON — validated against the catalog, else returned with the error."],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.55, 3.85, 3.0, "phase card " + (i + 1));
    await iconCircle(s, phases[i][0], x + 0.3, 1.8, 0.75, C.accent1, phases[i][1]);
    text(s, phases[i][1], { x: x + 1.2, y: 1.9, w: 2.5, h: 0.6, fontSize: 17, bold: true, color: C.text2,
      fontFace: THEME.headFontFace, valign: "middle" });
    text(s, phases[i][2], { x: x + 0.3, y: 2.75, w: 3.3, h: 1.7, fontSize: 14 });
  }
  text(s, "Statistical discipline in every prompt", { x: 0.6, y: 4.85, w: 12, h: 0.45, fontSize: 18, bold: true,
    color: C.text2, fontFace: THEME.headFontFace });
  const disc = ["Gaps below one validation SE are noise", "No seed re-runs of a finished configuration",
                "3 same-category tries without gain → switch category", "After a collapse, lower the learning rate"];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + i * 3.08;
    card(s, x, 5.4, 2.9, 1.15, "discipline card " + (i + 1), C.background2);
    text(s, disc[i], { x: x + 0.2, y: 5.5, w: 2.5, h: 0.95, fontSize: 14, valign: "middle" });
  }
  s.addNotes("Two LLM calls per decision. The review is forced to back its claims with evidence that the " +
    "runner checks. The controller still has hard rules: limits, no stop before a success, rule-based fallback " +
    "when replies stay invalid.");

  // ------------------------------------------------------------------ 8 feedback, safety, budget
  s = content("System design");
  s.addText("Feedback in, guardrails around", { placeholder: "title" });
  const cols = [
    [fa.FaChartBar, "What the agent sees", C.accent1, ["Train–validation gap, per-class recall, confusion matrix",
      "Permutation importance and weakest slices (tabular)", "Most confident mistakes (text)",
      "Per-epoch loss and predictions: collapse is visible", "Score of averaging with the current best"]],
    [fa.FaShieldAlt, "LLM-written feature code", C.accent3, ["Static AST check: no imports, files, eval",
      "Trial run in an isolated subprocess", "Row independence: no statistics across rows",
      "Stored in the model, same transform for test", "Optuna tuning uses training-set CV only"]],
    [fa.FaReceipt, "Budget and audit", C.accent2, ["Worst-case cost reserved before sending",
      "Booked from the provider's token counts", "Unknown usage booked at the upper bound",
      "Wrap-up when 2 worst-case calls no longer fit", "Every call and decision in events.jsonl"]],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.55, 3.85, 5.0, "guardrail card " + (i + 1));
    await iconCircle(s, cols[i][0], x + 0.3, 1.8, 0.75, cols[i][2], cols[i][1]);
    text(s, cols[i][1], { x: x + 1.2, y: 1.9, w: 2.5, h: 0.6, fontSize: 17, bold: true, color: C.text2,
      fontFace: THEME.headFontFace, valign: "middle" });
    text(s, cols[i][3].map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < cols[i][3].length - 1 } })),
      { x: x + 0.3, y: 2.8, w: 3.3, h: 3.6, fontSize: 14, paraSpaceAfter: 8 });
  }
  s.addNotes("Feature code is the riskiest capability: the row-independence check rejects code that computes " +
    "statistics across rows, which would leak between test rows. The budget logic never books an unknown call " +
    "as zero.");

  // ------------------------------------------------------------------ 9 section: experiments
  pres.addSection({ title: "Experiments" });
  s = pres.addSlide({ masterName: "Section", sectionTitle: "Experiments" });
  s.addText("Experiments", { placeholder: "title" });
  s.addText("Two released tasks, eight development versions, three public datasets", { placeholder: "body" });

  // ------------------------------------------------------------------ 10 trajectories (native charts)
  s = content("Experiments");
  s.addText("Final runs: every experiment the agent chose", { placeholder: "title" });
  const coupon = [0.7498, 0.7483, 0.7631, 0.7547, 0.7552, 0.7635, 0.7611, 0.7458, 0.7650];
  const headl = [0.5223, 0.7670, 0.7085, 0.7660, 0.7670, 0.7553, 0.7766, 0.7426, 0.7606, 0.5000, 0.7606, 0.7628];
  function stackedRuns(values, selected) {
    const labels = values.map((_, i) => String(i + 1));
    return [
      { name: "experiment", labels, values: values.map((v, i) => (i === selected ? 0 : v)) },
      { name: "selected", labels, values: values.map((v, i) => (i === selected ? v : 0)) },
    ];
  }
  const runChart = (title, min, max) => ({
    barDir: "col", barGrouping: "stacked", chartColors: [HEX.accent5, HEX.accent2], showLegend: false,
    showTitle: true, title, titleFontSize: 14, titleColor: HEX.dk2, titleFontFace: "+mj-lt",
    valAxisMinVal: min, valAxisMaxVal: max, valAxisLabelFormatCode: "0.00", valAxisLabelFontSize: 11,
    catAxisLabelFontSize: 11, catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.dk1,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    valGridLine: { color: "D9DEE4", size: 0.5 }, catGridLine: { style: "none" }, barGapWidthPct: 40,
    showCatAxisTitle: true, catAxisTitle: "experiment", catAxisTitleFontSize: 11, catAxisTitleColor: HEX.accent5,
  });
  s.addChart(pres.charts.BAR, stackedRuns(coupon, 8), { x: 0.6, y: 1.4, w: 5.9, h: 3.4,
    ...runChart("Coupon — validation accuracy", 0.72, 0.775), objectName: "coupon trajectory chart" });
  s.addChart(pres.charts.BAR, stackedRuns(headl, 6), { x: 6.8, y: 1.4, w: 5.9, h: 3.4,
    ...runChart("Headlines — validation accuracy", 0.45, 0.80), objectName: "headlines trajectory chart" });
  card(s, 0.6, 5.0, 5.9, 1.6, "coupon note", C.background2);
  text(s, [{ text: "Agent stopped itself after 9: ", options: { bold: true, color: C.text2 } },
           { text: "from experiment 3 on, boosting variants stayed within one SE (0.0094). Selected #9 (orange): validation 0.765 → test 0.772." }],
       { x: 0.85, y: 5.15, w: 5.4, h: 1.3, fontSize: 14 });
  card(s, 6.8, 5.0, 5.9, 1.6, "headlines note", C.background2);
  text(s, [{ text: "Two collapses (#1, #10) visible at the bottom; ", options: { bold: true, color: C.text2 } },
           { text: "variants 0.74–0.78. Selected #7: validation 0.777 → test 0.752, the optimism of picking the best of close variants." }],
       { x: 7.05, y: 5.15, w: 5.4, h: 1.3, fontSize: 14 });
  s.addNotes("Coupon: the agent recognised that further boosting variants were within noise and stopped with " +
    "three experiments unused. Headlines: two runs collapsed to chance; the selected run is the best of several " +
    "near-equal variants, and its test score is lower than its validation score, as expected with 940 " +
    "validation rows.");

  // ------------------------------------------------------------------ 11 case study
  s = content("Experiments");
  s.addText("Case study: the agent repairs its own first experiment", { placeholder: "title" });
  const chain = [
    ["#1", "0.522", "distilroberta, pair-swap off", "Collapsed: loss flat at 0.69, almost every prediction the same class.", C.accent4],
    ["#2", "0.767", "roberta-base, pair-swap on", "“The headlines are near-paraphrases and the label compares them” → train on both orders.", C.accent1],
    ["#3", "0.709", "multilingual BERT", "Tried another pretrained model; clearly worse, dropped.", C.accent5],
    ["#7", "0.777", "roberta-base + text feature code", "Best validation score; delivered. Test 0.752.", C.accent2],
  ];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + i * 3.08;
    card(s, x, 1.6, 2.85, 4.2, "chain card " + (i + 1));
    text(s, "Experiment " + chain[i][0], { x: x + 0.25, y: 1.8, w: 2.4, h: 0.4, fontSize: 14, color: C.accent5 });
    text(s, chain[i][1], { x: x + 0.25, y: 2.2, w: 2.4, h: 0.9, fontSize: 44, bold: true, color: chain[i][4],
      fontFace: THEME.headFontFace, valign: "middle" });
    text(s, chain[i][2], { x: x + 0.25, y: 3.15, w: 2.4, h: 0.65, fontSize: 15, bold: true, color: C.text2 });
    text(s, chain[i][3], { x: x + 0.25, y: 3.85, w: 2.4, h: 1.8, fontSize: 14 });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + 2.88, y: 3.7, w: 0.17, h: 0, line: { color: HEX.accent5,
      width: 1.5, endArrowType: "triangle" }, objectName: "chain arrow " + (i + 1) });
  }
  text(s, "The task description is never shown to the agent: it inferred the comparative relation from the data and the collapse diagnostics.",
       { x: 0.6, y: 6.05, w: 12.1, h: 0.6, fontSize: 15, italic: true, color: C.text2 });
  s.addNotes("This is our clearest example of autonomous improvement from feedback. The per-epoch diagnostics " +
    "showed the collapse, the review diagnosed the missing pair-swap augmentation, and the next experiment " +
    "fixed it — no human involved.");

  // ------------------------------------------------------------------ 12 development versions (native charts)
  s = content("Experiments");
  s.addText("Eight versions: accuracy flat, cost and behaviour improved", { placeholder: "title" });
  const ver = ["v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8"];
  const cTest = [0.7828, 0.7765, 0.7718, 0.7714, null, 0.7710, 0.7639, 0.7718];
  const hTest = [0.7645, null, 0.7550, 0.7525, 0.7525, 0.7556, 0.7540, 0.7522];
  const cCost = [11.54, 4.09, 18.87, 13.75, 7.82, 5.83, 4.00, 8.98];
  const hCost = [10.41, 0, 17.09, 8.95, 9.41, 4.62, 3.18, 8.56];
  const common = { catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, catAxisLabelColor: HEX.dk1,
    valAxisLabelColor: HEX.dk1, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    valGridLine: { color: "D9DEE4", size: 0.5 }, catGridLine: { style: "none" }, showLegend: true,
    legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt", chartColors: [HEX.accent1, HEX.accent2],
    showTitle: true, titleFontSize: 14, titleColor: HEX.dk2, titleFontFace: "+mj-lt" };
  s.addChart(pres.charts.LINE, [
    { name: "Coupon", labels: ver, values: cTest }, { name: "Headlines", labels: ver, values: hTest },
  ], { x: 0.6, y: 1.4, w: 6.3, h: 3.9, ...common, title: "Test accuracy (1 SE ≈ 0.008)", lineSize: 2,
       lineDataSymbol: "circle", lineDataSymbolSize: 7, valAxisMinVal: 0.74, valAxisMaxVal: 0.79,
       valAxisLabelFormatCode: "0.000", displayBlanksAs: "gap", objectName: "version accuracy chart" });
  s.addChart(pres.charts.BAR, [
    { name: "Coupon", labels: ver, values: cCost }, { name: "Headlines", labels: ver, values: hCost },
  ], { x: 7.1, y: 1.4, w: 5.6, h: 3.9, ...common, title: "LLM cost per task (RMB, cap 20)", barDir: "col",
       barGrouping: "clustered", valAxisMinVal: 0, valAxisMaxVal: 20, valAxisMajorUnit: 5, barGapWidthPct: 60,
       objectName: "version cost chart" });
  const vnotes = [["v1", "1 call per step, ≤ 50 experiments: highest test, most inflated validation"],
                  ["v3–v4", "Optuna, 1-SE rule, noise in prompt: cost peaked at 18.9 RMB"],
                  ["v6–v8", "Lessons, replay-tested prompts, 1 review: 3–9 RMB, no seed re-runs"]];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 5.5, 3.85, 1.1, "version note " + (i + 1), C.background2);
    text(s, [{ text: vnotes[i][0] + "  ", options: { bold: true, color: C.accent1 } }, { text: vnotes[i][1] }],
         { x: x + 0.2, y: 5.6, w: 3.45, h: 0.9, fontSize: 13, valign: "middle" });
  }
  s.addNotes("Every version lies within about one to two standard errors on test, so one run per version " +
    "cannot rank them. What clearly changed is the process: lower cost, no seed re-runs, and the agent stops " +
    "when further experiments are within noise. Gaps: headlines was not run with v2, the coupon run of v5 was " +
    "interrupted by read timeouts. All runs, including failed ones, are listed in the report's appendix B.");

  // ------------------------------------------------------------------ 13 offline replay
  s = content("Experiments");
  s.addText("Testing prompts without full runs: offline replay", { placeholder: "title" });
  const replay = [["195", "decision states rebuilt from audit logs"], ["23", "flagged as known mistakes"],
                  ["0 / 7", "replayed states still flagged after the fix"], ["9.13 RMB", "for both replays ≈ one formal run"]];
  for (let i = 0; i < 4; i++) {
    const y = 1.5 + i * 1.3;
    text(s, replay[i][0], { x: 0.6, y, w: 2.6, h: 0.9, fontSize: 40, bold: true, color: i === 2 ? C.accent3 : C.accent1,
      fontFace: THEME.headFontFace, valign: "middle" });
    text(s, replay[i][1], { x: 3.3, y: y + 0.15, w: 3.2, h: 0.7, fontSize: 15, valign: "middle" });
  }
  card(s, 6.9, 1.5, 5.8, 5.0, "replay explanation card");
  await iconCircle(s, fa.FaHistory, 7.2, 1.75, 0.75, C.accent1, "replay");
  text(s, "How it works", { x: 8.1, y: 1.85, w: 4.4, h: 0.55, fontSize: 18, bold: true, color: C.text2,
    fontFace: THEME.headFontFace, valign: "middle" });
  text(s, [
    { text: "events.jsonl holds everything the planner saw before each decision", options: { bullet: true, breakLine: true } },
    { text: "replay asks only that decision again with the current prompts (≈ 0.5 RMB)", options: { bullet: true, breakLine: true } },
    { text: "a checker flags seed re-runs, a 4th try in one category, useless max_length", options: { bullet: true, breakLine: true } },
    { text: "found a prompt loophole (“seed copies as ensemble members”), fixed, re-replayed clean", options: { bullet: true } },
  ], { x: 7.2, y: 2.75, w: 5.2, h: 3.6, fontSize: 15, paraSpaceAfter: 10 });
  s.addNotes("A full formal run costs 5 to 20 RMB, too expensive per prompt edit. Replaying single decisions " +
    "from the logs gave us a cheap regression test for the prompts; idea adapted from the training-free parts of " +
    "ML-Agent.");

  // ------------------------------------------------------------------ 14 generality
  s = content("Experiments");
  s.addText("Generality check on public data", { placeholder: "title" });
  const pub = [
    [fa.FaTable, "Covertype", "tabular · 7 classes", "0.668", "macro F1", "soft-voting ensemble"],
    [fa.FaNewspaper, "20 Newsgroups", "one text column · 5 classes", "0.891", "macro F1", "roberta-base"],
    [fa.FaImage, "CIFAR-10", "images · 10 classes", "0.878", "accuracy", "ResNet-18 fine-tune"],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.55, 3.85, 3.9, "public card " + (i + 1));
    await iconCircle(s, pub[i][0], x + 0.3, 1.8, 0.75, C.accent1, pub[i][1]);
    text(s, pub[i][1], { x: x + 1.2, y: 1.9, w: 2.5, h: 0.55, fontSize: 18, bold: true, color: C.text2,
      fontFace: THEME.headFontFace, valign: "middle" });
    text(s, pub[i][2], { x: x + 0.3, y: 2.75, w: 3.3, h: 0.4, fontSize: 14, color: C.accent5 });
    text(s, pub[i][3], { x: x + 0.3, y: 3.2, w: 3.3, h: 1.0, fontSize: 48, bold: true, color: C.accent1,
      fontFace: THEME.headFontFace, valign: "middle" });
    text(s, `test ${pub[i][4]} · ${pub[i][5]}`, { x: x + 0.3, y: 4.3, w: 3.3, h: 0.8, fontSize: 14 });
  }
  text(s, "Full pipeline including refit, one test evaluation and main.py predict on the saved model — run with the rule-based planner (no LLM cost). Pipeline checks for the unseen task, not course results.",
       { x: 0.6, y: 5.75, w: 12.1, h: 0.8, fontSize: 15, color: C.text2 });
  s.addNotes("The released tasks cover only tabular and text-pair binary classification. These runs show the " +
    "same code handles images, multiclass, a single text column and macro F1 end to end.");

  // ------------------------------------------------------------------ 15 limitations
  pres.addSection({ title: "Closing" });
  s = content("Closing");
  s.addText("Limitations we know about", { placeholder: "title" });
  const lim = [
    [fa.FaRulerHorizontal, "Lengths in characters, not tokens", "The agent twice raised max_length although 128 tokens already fit — a wasted experiment."],
    [fa.FaExchangeAlt, "Pair relation must be inferred", "Without the task description the first text-pair run starts without pair-swap and collapses once."],
    [fa.FaArrowDown, "Validation optimism", "Best of several close variants on 940 rows: 0.777 validation vs 0.752 test."],
    [fa.FaDice, "One run per version", "LLM decisions are sampled; differences below ~2 SE are not conclusive."],
    [fa.FaMicrochip, "Few models per modality", "Text needs a transformer, images a pretrained ResNet: slow without GPU, need cached weights."],
    [fa.FaBook, "Lessons from released tasks", "Phrased generally, no dataset names, but counted on these two tasks."],
  ];
  for (let i = 0; i < 6; i++) {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.6 + col * 6.15, y = 1.5 + row * 1.7;
    card(s, x, y, 5.9, 1.5, "limitation card " + (i + 1));
    await iconCircle(s, lim[i][0], x + 0.25, y + 0.35, 0.75, C.accent2, lim[i][1]);
    text(s, lim[i][1], { x: x + 1.2, y: y + 0.15, w: 4.5, h: 0.45, fontSize: 16, bold: true, color: C.text2 });
    text(s, lim[i][2], { x: x + 1.2, y: y + 0.6, w: 4.5, h: 0.8, fontSize: 14 });
  }
  s.addNotes("Be upfront: these are all visible in our own logs. The first one has a clear general fix — report " +
    "tokenised lengths in the data profile.");

  // ------------------------------------------------------------------ 16 takeaways
  s = pres.addSlide({ masterName: "Section", sectionTitle: "Closing" });
  s.addText("Takeaways", { placeholder: "title" });
  s.addText([
    { text: "One agent, no task-specific code: tabular, text and image run through the same loop", options: { bullet: true, breakLine: true } },
    { text: "Accuracy on released tasks is within noise across versions; the gains are in cost, robustness and explainable decisions", options: { bullet: true, breakLine: true } },
    { text: "Every number is backed by events.jsonl: calls, tokens, cost, reviews, decisions", options: { bullet: true } },
  ], { placeholder: "body", fontSize: 18, paraSpaceAfter: 10 });
  s.addNotes("Close with the three messages and invite questions. Useful backup material: report.pdf appendix B " +
    "lists all formal runs; outputs/<run>/report.md shows each run's research notes.");

  await pres.writeFile({ fileName: OUT });
  if (SKILL_THEME) {
    const { applyTheme } = require(SKILL_THEME);
    await applyTheme(OUT, THEME);
  }
  console.log("wrote", OUT);
}

main().catch((e) => { console.error(e); process.exit(1); });
