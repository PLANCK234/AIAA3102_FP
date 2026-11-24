// Build docs/report/SuperAgent_presentation.pptx and narration.md.
// Titles and speaker notes come from narration.json; figures are those of report.pdf (figures/*.png).
//   NODE_PATH=<dir>/node_modules APPLY_THEME_JS=<pptx skill>/scripts/apply_theme.js node docs/report/build_slides.js
// Needs pptxgenjs, react, react-dom, react-icons and sharp (documentation only, not agent dependencies).

const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

const OUT = path.join(__dirname, "SuperAgent_presentation.pptx");
const FIG = (name) => path.join(__dirname, "figures", name + ".png");
const SCRIPT = JSON.parse(fs.readFileSync(path.join(__dirname, "narration.json"), "utf8"));
const RUNS = JSON.parse(fs.readFileSync(path.join(__dirname, "data", "runs.json"), "utf8")).runs;
const coupon = RUNS.find((r) => r.run === "20261121-120449-coupon-222314");
const heads = RUNS.find((r) => r.run === "20261121-120449-headlines-2caf95");

const THEME = {
  name: "Learning to Doubt", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "14212B", lt1: "FFFFFF", dk2: "0C1D29", lt2: "F3F6F8", accent1: "2A78D6", accent2: "EB6834",
    accent3: "16805A", accent4: "C8372D", accent5: "5F6C76", accent6: "B77900", hlink: "2A78D6", folHlink: "5F6C76" },
};

async function icon(Comp) {
  const svg = renderToStaticMarkup(React.createElement(Comp, { color: "#FFFFFF", size: "256" }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Learning to Doubt";
  pres.author = "AIAA 3102 project group";
  const C = pres.SchemeColor;

  const titleBox = (o) => ({ placeholder: { options: { name: "title", type: "title", bold: true, align: "left", margin: 0, ...o }, text: "Title" } });
  const bodyBox = (o) => ({ placeholder: { options: { name: "body", type: "body", align: "left", margin: 0, valign: "top", ...o }, text: "Text" } });
  pres.defineSlideMaster({ title: "Night", background: { color: THEME.colors.dk2 }, objects: [
    titleBox({ x: 0.8, y: 0.7, w: 11.7, h: 1.2, fontSize: 48, color: C.background1, valign: "middle" }),
    bodyBox({ x: 0.8, y: 1.95, w: 11.0, h: 0.7, fontSize: 20, color: C.background2 })] });
  pres.defineSlideMaster({ title: "Story", background: { color: THEME.colors.lt1 }, objects: [
    titleBox({ x: 0.65, y: 0.4, w: 12.0, h: 0.95, fontSize: 36, color: C.text2, valign: "middle" })],
    slideNumber: { x: 12.1, y: 6.98, w: 0.6, h: 0.3, fontSize: 11, color: C.accent5, align: "right" } });

  let n = 0;
  const times = [];
  function slide(section, master = "Story") {
    const item = SCRIPT[n++];
    const s = pres.addSlide({ masterName: master, sectionTitle: section });
    s.addText(item.title, { placeholder: "title" });
    s.addNotes(item.text);
    times.push(item.text.split(/\s+/).length / 135 * 60);
    return s;
  }
  const text = (s, v, o) => s.addText(v, { isTextBox: true, margin: 0, fontSize: 18, color: C.text1, valign: "top", ...o });
  const head = (s, v, o) => text(s, v, { fontFace: THEME.headFontFace, bold: true, color: C.text2, ...o });
  const panel = (s, x, y, w, h, name, fill = C.background2) => s.addShape(pres.shapes.ROUNDED_RECTANGLE,
    { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { type: "none" }, objectName: name });
  async function badge(s, Comp, x, y, d, fill, name) {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: name + " badge" });
    s.addImage({ data: await icon(Comp), x: x + d * 0.25, y: y + d * 0.25, w: d * 0.5, h: d * 0.5, altText: name, objectName: name + " icon" });
  }
  function fig(s, name, x, y, w, ratio, alt) { s.addImage({ path: FIG(name), x, y, w, h: w * ratio, altText: alt, objectName: name }); }

  // 1
  pres.addSection({ title: "The question" });
  let s = slide("The question", "Night");
  s.addText("How a general classification SuperAgent learned when to stop", { placeholder: "body" });
  s.addImage({ path: FIG("cover_art"), x: 3.15, y: 2.45, w: 6.95, h: 6.95 * 1680 / 2382, altText: "All 239 experiments of 25 formal runs", objectName: "cover art" });
  text(s, "唐国富 Guofu TANG\n陈泳如 Yongru CHEN\n侯伯咏", { x: 0.8, y: 5.3, w: 2.9, h: 1.05, fontSize: 15, color: C.background1 });
  text(s, "AIAA 3102 · Final Project", { x: 0.8, y: 6.5, w: 2.9, h: 0.35, fontSize: 13, color: C.background2 });
  text(s, "Each dot: one experiment.\nHeight: validation accuracy.\nBright: submitted runs.", { x: 10.3, y: 5.3, w: 2.5, h: 1.05, fontSize: 13, color: C.background2 });

  // 2
  s = slide("The question");
  const rules = [[fa.FaShapes, "Any task", "tables, text, images"], [fa.FaUserSlash, "No steering", "the agent chooses"],
    [fa.FaLock, "Test opens once", "after the model is fixed"], [fa.FaCoins, "20 RMB", "of LLM calls per task"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.65 + i * 3.07;
    panel(s, x, 1.9, 2.8, 3.9, rules[i][1] + " panel");
    await badge(s, rules[i][0], x + 0.9, 2.3, 1.0, i === 3 ? C.accent2 : C.accent1, rules[i][1]);
    head(s, rules[i][1], { x: x + 0.1, y: 3.75, w: 2.6, h: 0.55, fontSize: 24, align: "center" });
    text(s, rules[i][2], { x: x + 0.15, y: 4.4, w: 2.5, h: 0.8, fontSize: 18, align: "center" });
  }

  // 3
  pres.addSection({ title: "The machine" });
  s = slide("The machine");
  fig(s, "architecture", 1.45, 1.5, 10.4, 1086 / 2100, "Agent, runner and engine with labelled data flow");

  // 4
  s = slide("The machine");
  fig(s, "decision_loop", 0.65, 1.65, 12.0, 516 / 2100, "Review, verify, decide, run, diagnose");
  const checks = [[fa.FaCheckDouble, "Claims", "quoted numbers must exist"], [fa.FaCode, "Code", "runs in a sandbox first"], [fa.FaReceipt, "Money", "worst case is reserved"]];
  for (let i = 0; i < 3; i++) {
    const x = 0.65 + i * 4.1;
    await badge(s, checks[i][0], x, 5.2, 0.85, i === 2 ? C.accent2 : C.accent1, checks[i][1]);
    head(s, checks[i][1], { x: x + 1.05, y: 5.17, w: 2.8, h: 0.45, fontSize: 22 });
    text(s, checks[i][2], { x: x + 1.05, y: 5.65, w: 2.9, h: 0.4 });
  }

  // 5
  pres.addSection({ title: "The failure" });
  s = slide("The failure");
  fig(s, "v1_headlines", 0.65, 1.45, 12.0, 855 / 2100, "Version 1: 41 experiments on the headline task");
  text(s, [{ text: "0.796", options: { bold: true, color: C.accent2, fontSize: 26 } }, { text: " on validation, " },
    { text: "0.765", options: { bold: true, fontSize: 26 } }, { text: " on test" }], { x: 0.65, y: 6.4, w: 9, h: 0.5, valign: "middle" });

  // 6
  s = slide("The failure");
  const fails = [["0 of 19", "seed re-runs beat the best by more than one standard error"], ["0.510 → 0.518", "a collapse, repeated with only a new seed"],
    ["18.87 RMB", "spent before the final plan could run"]];
  for (let i = 0; i < 3; i++) {
    const y = 1.75 + i * 1.65;
    head(s, fails[i][0], { x: 0.65, y, w: 5.5, h: 1.2, fontSize: 54, color: i === 1 ? C.accent4 : C.accent2, valign: "middle" });
    text(s, fails[i][1], { x: 6.4, y, w: 6.1, h: 1.2, fontSize: 24, valign: "middle" });
  }

  // 7
  pres.addSection({ title: "The change" });
  s = slide("The change");
  const pairs = [["Noise looks like progress", "It sees how noisy its scores are"], ["Claims go unchecked", "Quoted evidence is verified"],
    ["Same idea, again", "Three tries, then switch"], ["Weak models use up slots", "They left the menu"]];
  text(s, "Before", { x: 0.65, y: 1.5, w: 5.2, h: 0.4, color: C.accent5 });
  text(s, "After", { x: 7.1, y: 1.5, w: 5.2, h: 0.4, color: C.accent1 });
  for (let i = 0; i < 4; i++) {
    const y = 2.0 + i * 1.15;
    panel(s, 0.65, y, 5.5, 0.95, "before " + (i + 1));
    panel(s, 7.1, y, 5.55, 0.95, "after " + (i + 1), C.accent1);
    text(s, pairs[i][0], { x: 0.95, y, w: 5.0, h: 0.95, fontSize: 21, valign: "middle", color: C.accent5 });
    text(s, pairs[i][1], { x: 7.4, y, w: 5.1, h: 0.95, fontSize: 21, valign: "middle", bold: true, color: C.background1 });
    s.addShape(pres.shapes.LINE, { x: 6.3, y: y + 0.475, w: 0.65, h: 0, line: { color: C.accent5, width: 2, endArrowType: "triangle" }, objectName: "arrow " + (i + 1) });
  }

  // 8
  s = slide("The change");
  const marks = ["f", "f", "f", "f", "f", "f", "n", "n", "j"];
  const look = { f: [fa.FaCheck, C.accent3, "fixed"], n: [fa.FaTimes, C.accent4, "no effect"], j: [fa.FaQuestion, C.accent6, "judgement call"] };
  for (let i = 0; i < 9; i++) {
    const x = 0.75 + (i % 3) * 1.75, y = 1.75 + Math.floor(i / 3) * 1.65;
    await badge(s, look[marks[i]][0], x, y, 1.3, look[marks[i]][1], "decision " + (i + 1) + " " + look[marks[i]][2]);
  }
  const counts = [["6", "mistakes fixed", C.accent3], ["2", "answers with no effect", C.accent4], ["1", "judgement call", C.accent6]];
  for (let i = 0; i < 3; i++) {
    head(s, counts[i][0], { x: 6.5, y: 1.75 + i * 1.1, w: 0.9, h: 0.9, fontSize: 48, color: counts[i][2], valign: "middle" });
    text(s, counts[i][1], { x: 7.5, y: 1.75 + i * 1.1, w: 5, h: 0.9, fontSize: 24, valign: "middle" });
  }
  panel(s, 6.5, 5.2, 6.15, 1.2, "caveat panel");
  text(s, "We changed the checker after seeing one flag, so this is not independent proof.", { x: 6.8, y: 5.2, w: 5.6, h: 1.2, valign: "middle" });

  // 9, 10
  pres.addSection({ title: "The runs" });
  s = slide("The runs");
  fig(s, "coupon_run", 0.65, 1.4, 10.4, 900 / 2100, "Coupon run: nine experiments");
  panel(s, 0.65, 5.95, 12.0, 0.95, "quote panel");
  text(s, "“No remaining experiment can plausibly improve the best validation score by more than noise.”", { x: 0.95, y: 5.95, w: 11.4, h: 0.95, italic: true, fontSize: 19, valign: "middle", fontFace: THEME.headFontFace });
  head(s, "9 of 12", { x: 11.15, y: 2.4, w: 1.6, h: 0.6, fontSize: 28, color: C.accent1 });
  text(s, "experiments used", { x: 11.15, y: 3.0, w: 1.6, h: 0.7, fontSize: 16 });

  s = slide("The runs");
  fig(s, "headline_run", 0.65, 1.4, 10.4, 870 / 2100, "Headline run: twelve experiments");
  panel(s, 0.65, 5.95, 12.0, 0.95, "quote panel");
  text(s, "“…swapping the two headlines flips the label.”", { x: 0.95, y: 5.95, w: 11.4, h: 0.95, italic: true, fontSize: 19, valign: "middle", fontFace: THEME.headFontFace });
  head(s, "0.522\n→ 0.767", { x: 11.15, y: 2.3, w: 1.75, h: 1.1, fontSize: 26, color: C.accent2 });
  text(s, "in one step", { x: 11.15, y: 3.45, w: 1.6, h: 0.4, fontSize: 16 });

  // 11
  pres.addSection({ title: "The verdict" });
  s = slide("The verdict");
  const res = [["Coupon", coupon, C.accent1], ["Headlines", heads, C.accent2]];
  for (let i = 0; i < 2; i++) {
    const x = 0.65 + i * 6.15;
    panel(s, x, 1.65, 5.85, 3.2, res[i][0] + " panel");
    head(s, res[i][0], { x: x + 0.4, y: 1.85, w: 5, h: 0.55, fontSize: 24 });
    head(s, res[i][1].test.toFixed(4), { x: x + 0.4, y: 2.4, w: 5.2, h: 1.4, fontSize: 80, color: res[i][2], valign: "middle" });
    text(s, `test accuracy · ${res[i][1].experiments.length} experiments · ${res[i][1].cost.toFixed(2)} RMB`, { x: x + 0.4, y: 4.0, w: 5.2, h: 0.5 });
  }
  const zeros = [["0", "human interventions"], ["0", "seed re-runs"], ["0", "unknown charges"]];
  for (let i = 0; i < 3; i++) {
    head(s, zeros[i][0], { x: 0.65 + i * 4.1, y: 5.25, w: 0.8, h: 1.0, fontSize: 54, valign: "middle" });
    text(s, zeros[i][1], { x: 1.45 + i * 4.1, y: 5.25, w: 3.0, h: 1.0, fontSize: 22, valign: "middle" });
  }

  // 12
  s = slide("The verdict");
  fig(s, "scoreboard_coupon", 0.55, 1.45, 4.75, 885 / 1020, "Coupon runs: validation and test");
  fig(s, "scoreboard_headlines", 5.4, 1.45, 4.75, 759 / 1020, "Headline runs: validation and test");
  head(s, "v1 is ahead", { x: 10.4, y: 1.7, w: 2.5, h: 0.5, fontSize: 24 });
  text(s, [{ text: "+0.011 coupon", options: { bold: true, color: C.accent1, breakLine: true } }, { text: "p = 0.071", options: { breakLine: true } },
    { text: "+0.012 headlines", options: { bold: true, color: C.accent2, breakLine: true } }, { text: "p = 0.036" }], { x: 10.4, y: 2.35, w: 2.6, h: 1.6 });
  text(s, "Uncorrected for 18 comparisons", { x: 10.4, y: 4.05, w: 2.5, h: 0.7, fontSize: 15, color: C.accent5 });
  text(s, [{ text: "○ ", options: { bold: true, color: C.accent5 } }, { text: "validation   " }, { text: "● ", options: { bold: true, color: C.accent1 } }, { text: "test, ± 1 standard error" }], { x: 0.65, y: 6.0, w: 9, h: 0.5, fontSize: 18 });

  // 13
  s = slide("The verdict");
  const pub = [[fa.FaTable, "Table", "7 classes", "0.668", "macro F1"], [fa.FaNewspaper, "Text", "5 topics", "0.891", "macro F1"], [fa.FaImage, "Images", "10 classes", "0.878", "accuracy"]];
  for (let i = 0; i < 3; i++) {
    const x = 0.65 + i * 4.1;
    panel(s, x, 1.65, 3.8, 3.9, pub[i][1] + " panel");
    await badge(s, pub[i][0], x + 0.3, 1.95, 0.9, C.accent1, pub[i][1]);
    head(s, pub[i][1], { x: x + 1.4, y: 1.95, w: 2.3, h: 0.5, fontSize: 24 });
    text(s, pub[i][2], { x: x + 1.4, y: 2.45, w: 2.3, h: 0.4 });
    head(s, pub[i][3], { x: x + 0.3, y: 3.2, w: 3.3, h: 1.1, fontSize: 60, color: C.accent1, valign: "middle" });
    text(s, "test " + pub[i][4], { x: x + 0.3, y: 4.5, w: 3.3, h: 0.5 });
  }
  text(s, "Rule-based planner, no LLM. Tests the pipeline, not the agent's judgement.", { x: 0.65, y: 5.95, w: 12, h: 0.5, fontSize: 20, color: C.accent5 });

  // 14
  s = slide("The verdict");
  const lim = [[fa.FaEye, "We saw test scores", "between versions"], [fa.FaDice, "One run", "per version"], [fa.FaBook, "Lessons come", "from the same two tasks"], [fa.FaExclamation, "Rules are requests", "and one was broken"]];
  for (let i = 0; i < 4; i++) {
    const x = 0.65 + (i % 2) * 6.15, y = 1.75 + Math.floor(i / 2) * 2.4;
    panel(s, x, y, 5.85, 2.0, "limit " + (i + 1));
    await badge(s, lim[i][0], x + 0.4, y + 0.45, 1.1, C.accent2, lim[i][1]);
    head(s, lim[i][1], { x: x + 1.85, y: y + 0.45, w: 3.8, h: 0.55, fontSize: 26 });
    text(s, lim[i][2], { x: x + 1.85, y: y + 1.05, w: 3.8, h: 0.5, fontSize: 21 });
  }

  // 15
  s = slide("The verdict", "Night");
  s.addText("Questions?", { placeholder: "body" });
  const last = [["Readable", "every decision is on record"], ["Cheaper", "under 9 RMB per task"], ["Bounded", "it can decide to stop"]];
  for (let i = 0; i < 3; i++) {
    head(s, last[i][0], { x: 0.8 + i * 4.0, y: 3.5, w: 3.7, h: 0.8, fontSize: 36, color: i === 1 ? C.accent2 : C.background1 });
    text(s, last[i][1], { x: 0.8 + i * 4.0, y: 4.35, w: 3.6, h: 0.8, fontSize: 20, color: C.background2 });
  }
  if (n !== SCRIPT.length) throw new Error(`slides ${n} != narration ${SCRIPT.length}`);

  await pres.writeFile({ fileName: OUT });
  if (process.env.APPLY_THEME_JS) await require(process.env.APPLY_THEME_JS).applyTheme(OUT, THEME);

  const total = times.reduce((a, b) => a + b, 0);
  const clock = (t) => `${Math.floor(t / 60)}:${String(Math.round(t % 60)).padStart(2, "0")}`;
  let md = `# Learning to Doubt: speaker script\n\n${SCRIPT.length} slides, about ${Math.round(total / 60)} minutes at 135 words per minute, plus pauses. The same text is in the slide notes.\n`;
  SCRIPT.forEach((x, i) => { md += `\n## ${i + 1}. ${x.title}\n\n*about ${clock(times[i])}*\n\n${x.text}\n`; });
  fs.writeFileSync(path.join(__dirname, "narration.md"), md, "utf8");
  console.log("wrote", OUT, clock(total));
}

main().catch((e) => { console.error(e); process.exit(1); });
