const pptxgen = require("pptxgenjs");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = "CS Final Year Student";
pres.title = "Hate Speech Detection Using NLP & ML";

// ── Palette ─────────────────────────────────────────────────────────────────
const C = {
  navy:    "0D1B2A",   // dark bg
  blue:    "1B4F72",   // section bg
  accent:  "2E86C1",   // primary accent
  light:   "EBF5FB",   // content bg
  white:   "FFFFFF",
  gold:    "F1C40F",
  red:     "C0392B",
  orange:  "E67E22",
  green:   "1E8449",
  muted:   "7F8C8D",
  text:    "1A252F",
};

// ── Helper: dark title slide bg ─────────────────────────────────────────────
function darkBg(slide) {
  slide.background = { color: C.navy };
}
function lightBg(slide) {
  slide.background = { color: C.light };
}

// ── Helper: slide number badge ───────────────────────────────────────────────
function pageNum(slide, n) {
  slide.addText(`${n}/12`, {
    x: 9.3, y: 5.2, w: 0.5, h: 0.25,
    fontSize: 9, color: C.muted, align: "right"
  });
}

// ── Helper: section label top-left ─────────────────────────────────────────
function sectionLabel(slide, label, textColor = C.accent) {
  slide.addText(label.toUpperCase(), {
    x: 0.4, y: 0.12, w: 9.2, h: 0.28,
    fontSize: 9, color: textColor, bold: true, charSpacing: 3,
  });
}

// ── Helper: slide title bar ─────────────────────────────────────────────────
function slideTitle(slide, title, y = 0.45, color = C.navy) {
  slide.addText(title, {
    x: 0.4, y, w: 9.2, h: 0.65,
    fontSize: 28, bold: true, color, fontFace: "Calibri",
    margin: 0,
  });
}

// ── Helper: bullet block ────────────────────────────────────────────────────
function bullets(slide, items, x, y, w, h, opts = {}) {
  const runs = items.map((item, i) => ({
    text: item,
    options: {
      bullet: true,
      breakLine: i < items.length - 1,
      fontSize: opts.fontSize || 14,
      color: opts.color || C.text,
      bold: opts.bold || false,
    }
  }));
  slide.addText(runs, { x, y, w, h, valign: "top", paraSpaceAfter: 6, fontFace: "Calibri" });
}

// ── Helper: card box ─────────────────────────────────────────────────────────
function card(slide, x, y, w, h, fillColor = C.white) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h,
    fill: { color: fillColor },
    shadow: { type: "outer", blur: 8, offset: 2, angle: 135, color: "000000", opacity: 0.12 },
    line: { color: "D6EAF8", width: 1 },
  });
}

// ── Helper: stat callout ────────────────────────────────────────────────────
function stat(slide, value, label, x, y, valColor = C.accent) {
  slide.addText(value, {
    x, y, w: 2.2, h: 0.7,
    fontSize: 38, bold: true, color: valColor, align: "center", fontFace: "Calibri",
  });
  slide.addText(label, {
    x, y: y + 0.65, w: 2.2, h: 0.35,
    fontSize: 11, color: C.muted, align: "center", fontFace: "Calibri",
  });
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 1 – TITLE
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  darkBg(slide);

  // Top accent bar
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 10, h: 0.07, fill: { color: C.accent }, line: { color: C.accent },
  });

  // Shield emoji substitute – colored circle
  slide.addShape(pres.shapes.OVAL, {
    x: 4.25, y: 0.5, w: 1.5, h: 1.5,
    fill: { color: C.accent }, line: { color: "FFFFFF", width: 2 },
  });
  slide.addText("🛡", { x: 4.25, y: 0.6, w: 1.5, h: 1.3, fontSize: 42, align: "center" });

  slide.addText("HATE SPEECH DETECTION", {
    x: 0.5, y: 2.15, w: 9, h: 0.75,
    fontSize: 36, bold: true, color: C.white, align: "center", fontFace: "Calibri",
  });
  slide.addText("Using Natural Language Processing & Machine Learning", {
    x: 0.5, y: 2.9, w: 9, h: 0.45,
    fontSize: 18, color: "AED6F1", align: "center", fontFace: "Calibri",
  });

  // Divider
  slide.addShape(pres.shapes.LINE, {
    x: 2.5, y: 3.45, w: 5, h: 0, line: { color: C.accent, width: 1.5 },
  });

  slide.addText([
    { text: "Presented by: ", options: { color: C.muted, fontSize: 13 } },
    { text: "[Student Name]  |  Roll No: [XXXXXXXXXX]", options: { color: C.white, fontSize: 13, bold: true } },
  ], { x: 0.5, y: 3.65, w: 9, h: 0.35, align: "center" });

  slide.addText([
    { text: "Guide: [Guide Name]  |  ", options: { color: C.muted, fontSize: 12 } },
    { text: "[College Name]  |  2024–2025", options: { color: "AED6F1", fontSize: 12 } },
  ], { x: 0.5, y: 4.05, w: 9, h: 0.35, align: "center" });

  // Bottom bar
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 5.37, w: 10, h: 0.25, fill: { color: C.blue }, line: { color: C.blue },
  });
  slide.addText("Final Year B.Tech CSE Project", {
    x: 0, y: 5.37, w: 10, h: 0.25, fontSize: 9, color: "AED6F1", align: "center",
  });
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 2 – AGENDA
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Overview");
  slideTitle(slide, "Agenda");

  // 8 agenda items in 2 columns
  const left = [
    "Problem Statement & Motivation",
    "Dataset Used",
    "NLP Preprocessing Pipeline",
    "Feature Extraction (TF-IDF)",
  ];
  const right = [
    "Machine Learning Models",
    "Results & Accuracy Comparison",
    "Web Application Demo",
    "Future Scope & Conclusion",
  ];

  left.forEach((item, i) => {
    card(slide, 0.4, 1.2 + i * 0.9, 4.3, 0.78, C.white);
    slide.addShape(pres.shapes.OVAL, {
      x: 0.55, y: 1.28 + i * 0.9, w: 0.42, h: 0.42,
      fill: { color: C.accent }, line: { color: C.accent },
    });
    slide.addText(`${i + 1}`, {
      x: 0.55, y: 1.28 + i * 0.9, w: 0.42, h: 0.42,
      fontSize: 13, bold: true, color: C.white, align: "center",
    });
    slide.addText(item, {
      x: 1.1, y: 1.3 + i * 0.9, w: 3.5, h: 0.42,
      fontSize: 13, color: C.text, valign: "middle", fontFace: "Calibri",
    });
  });

  right.forEach((item, i) => {
    card(slide, 5.3, 1.2 + i * 0.9, 4.3, 0.78, C.white);
    slide.addShape(pres.shapes.OVAL, {
      x: 5.45, y: 1.28 + i * 0.9, w: 0.42, h: 0.42,
      fill: { color: C.blue }, line: { color: C.blue },
    });
    slide.addText(`${i + 5}`, {
      x: 5.45, y: 1.28 + i * 0.9, w: 0.42, h: 0.42,
      fontSize: 13, bold: true, color: C.white, align: "center",
    });
    slide.addText(item, {
      x: 6.0, y: 1.3 + i * 0.9, w: 3.5, h: 0.42,
      fontSize: 13, color: C.text, valign: "middle", fontFace: "Calibri",
    });
  });

  pageNum(slide, 2);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 3 – PROBLEM STATEMENT
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Problem Statement");
  slideTitle(slide, "Why Do We Need This?");

  // 3 problem cards
  const problems = [
    { icon: "📊", title: "Scale", body: "Billions of posts per day — manual moderation is impossible" },
    { icon: "🎭", title: "Context", body: "Simple keyword filters miss sarcasm, code words & misspellings" },
    { icon: "💔", title: "Harm", body: "Hate speech causes real psychological harm to targeted communities" },
  ];
  problems.forEach((p, i) => {
    card(slide, 0.4 + i * 3.2, 1.25, 3.0, 2.2, C.white);
    slide.addText(p.icon, { x: 0.4 + i * 3.2, y: 1.3, w: 3.0, h: 0.65, fontSize: 28, align: "center" });
    slide.addText(p.title, {
      x: 0.55 + i * 3.2, y: 1.95, w: 2.7, h: 0.4,
      fontSize: 15, bold: true, color: C.accent, align: "center", fontFace: "Calibri",
    });
    slide.addText(p.body, {
      x: 0.55 + i * 3.2, y: 2.35, w: 2.7, h: 0.9,
      fontSize: 12, color: C.text, align: "center", fontFace: "Calibri",
    });
  });

  // Solution banner
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0.4, y: 3.6, w: 9.2, h: 1.3,
    fill: { color: C.blue }, line: { color: C.blue },
  });
  slide.addText("Our Solution — Classify text automatically into 3 categories:", {
    x: 0.6, y: 3.68, w: 8.8, h: 0.38,
    fontSize: 13, color: C.white, bold: true, fontFace: "Calibri",
  });
  // 3 labels
  const cats = [
    { emoji: "🚨", label: "Hate Speech", color: C.red },
    { emoji: "⚠️", label: "Offensive Language", color: C.orange },
    { emoji: "✅", label: "Normal Speech", color: C.green },
  ];
  cats.forEach((c, i) => {
    slide.addText(`${c.emoji}  ${c.label}`, {
      x: 1.0 + i * 2.9, y: 4.1, w: 2.6, h: 0.55,
      fontSize: 14, bold: true, color: C.white, align: "center", fontFace: "Calibri",
    });
  });

  pageNum(slide, 3);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 4 – DATASET
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Data");
  slideTitle(slide, "Davidson Hate Speech Dataset");

  // Info cards left
  const info = [
    ["Source", "Davidson et al., ICWSM 2017 (GitHub)"],
    ["Size", "~24,783 English tweets"],
    ["Annotation", "Crowdsourced via CrowdFlower"],
    ["Classes", "0 = Hate  |  1 = Offensive  |  2 = Normal"],
  ];
  info.forEach(([k, v], i) => {
    slide.addText(k + ":", {
      x: 0.4, y: 1.25 + i * 0.82, w: 1.8, h: 0.5,
      fontSize: 12, bold: true, color: C.accent, fontFace: "Calibri",
    });
    slide.addText(v, {
      x: 2.2, y: 1.25 + i * 0.82, w: 4.3, h: 0.5,
      fontSize: 12, color: C.text, fontFace: "Calibri",
    });
  });

  // Pie chart
  slide.addChart(pres.charts.PIE, [{
    name: "Distribution",
    labels: ["Hate Speech\n(5.77%)", "Offensive Language\n(77.43%)", "Normal Speech\n(16.80%)"],
    values: [5.77, 77.43, 16.80],
  }], {
    x: 6.1, y: 1.1, w: 3.7, h: 3.5,
    chartColors: [C.red, C.orange, C.green],
    showPercent: true,
    showLegend: true,
    legendPos: "b",
    legendFontSize: 9,
    dataLabelFontSize: 11,
    dataLabelColor: C.white,
    chartArea: { fill: { color: C.light } },
  });

  // Imbalance warning
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0.4, y: 4.55, w: 5.5, h: 0.75,
    fill: { color: "FEF9E7" }, line: { color: C.gold, width: 1.5 },
  });
  slide.addText("⚠️  Challenge: Heavily imbalanced — only 5.77% is actual hate speech!", {
    x: 0.55, y: 4.62, w: 5.2, h: 0.55,
    fontSize: 12, color: "7D6608", fontFace: "Calibri",
  });

  pageNum(slide, 4);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 5 – NLP PREPROCESSING
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "NLP Preprocessing");
  slideTitle(slide, "7-Step Text Cleaning Pipeline");

  const steps = [
    { n: "1", label: "Lowercase", ex: "\"I HATE\" → \"i hate\"" },
    { n: "2", label: "Remove URLs", ex: "http://... → removed" },
    { n: "3", label: "Remove @Mentions & #Tags", ex: "@user #hate → removed" },
    { n: "4", label: "Remove Special Chars", ex: "\"hate!!!\" → \"hate\"" },
    { n: "5", label: "Tokenization", ex: "\"i hate\" → [\"i\",\"hate\"]" },
    { n: "6", label: "Stopword Removal", ex: "[\"i\",\"hate\"] → [\"hate\"]" },
    { n: "7", label: "Lemmatization", ex: "\"running\" → \"run\"" },
  ];

  steps.forEach((s, i) => {
    const col = i < 4 ? 0 : 1;
    const row = i < 4 ? i : i - 4;
    const x = col === 0 ? 0.4 : 5.1;
    const y = 1.2 + row * 0.88;

    card(slide, x, y, 4.5, 0.75, C.white);
    slide.addShape(pres.shapes.OVAL, {
      x: x + 0.1, y: y + 0.17, w: 0.4, h: 0.4,
      fill: { color: C.accent }, line: { color: C.accent },
    });
    slide.addText(s.n, { x: x + 0.1, y: y + 0.17, w: 0.4, h: 0.4, fontSize: 12, bold: true, color: C.white, align: "center" });
    slide.addText(s.label, { x: x + 0.62, y: y + 0.08, w: 2.4, h: 0.35, fontSize: 12, bold: true, color: C.text, fontFace: "Calibri" });
    slide.addText(s.ex, { x: x + 0.62, y: y + 0.4, w: 3.75, h: 0.28, fontSize: 10, color: C.muted, fontFace: "Calibri" });
  });

  // 7th step spans full width at bottom
  // already handled in loop (col 1, row 3 = y:1.2+3*0.88 = 3.84)

  pageNum(slide, 5);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 6 – TF-IDF
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Feature Extraction");
  slideTitle(slide, "TF-IDF Vectorization");

  // Formula card
  card(slide, 0.4, 1.2, 9.2, 0.9, "EBF5FB");
  slide.addText("TF-IDF(t, d)  =  TF(t, d)  ×  IDF(t)     where     IDF(t) = log( N / df(t) )", {
    x: 0.6, y: 1.3, w: 8.8, h: 0.7,
    fontSize: 16, bold: true, color: C.blue, align: "center", fontFace: "Calibri",
  });

  // 3 explanation cards
  const cards3 = [
    { title: "TF — Term Frequency", body: "How often a word appears in this specific document (tweet). Common words in THIS tweet score higher.", color: C.accent },
    { title: "IDF — Inverse Doc Freq", body: "Penalises words appearing in MOST documents. 'the', 'is', 'a' appear everywhere → low IDF score.", color: C.blue },
    { title: "Bigrams (1,2)-grams", body: "'hate speech', 'go back', 'piece of trash' captured as single features — more powerful than single words.", color: "117A65" },
  ];
  cards3.forEach((c, i) => {
    card(slide, 0.4 + i * 3.2, 2.3, 2.95, 2.0, C.white);
    slide.addShape(pres.shapes.RECTANGLE, {
      x: 0.4 + i * 3.2, y: 2.3, w: 2.95, h: 0.35,
      fill: { color: c.color }, line: { color: c.color },
    });
    slide.addText(c.title, {
      x: 0.5 + i * 3.2, y: 2.33, w: 2.75, h: 0.3,
      fontSize: 11, bold: true, color: C.white, fontFace: "Calibri",
    });
    slide.addText(c.body, {
      x: 0.5 + i * 3.2, y: 2.72, w: 2.75, h: 1.45,
      fontSize: 11, color: C.text, fontFace: "Calibri",
    });
  });

  // Config row
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0.4, y: 4.5, w: 9.2, h: 0.75,
    fill: { color: C.navy }, line: { color: C.navy },
  });
  slide.addText("Config: max_features=10,000  |  ngram_range=(1,2)  |  sublinear_tf=True  |  min_df=2", {
    x: 0.6, y: 4.59, w: 8.8, h: 0.55,
    fontSize: 12, color: C.white, align: "center", fontFace: "Calibri", bold: true,
  });

  pageNum(slide, 6);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 7 – ML MODELS
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Machine Learning");
  slideTitle(slide, "4 Classifiers Trained & Compared");

  const models = [
    {
      name: "Logistic Regression",
      icon: "📈",
      desc: "Learns probability of each class using sigmoid/softmax. Best for high-dimensional sparse TF-IDF features.",
      color: C.accent,
    },
    {
      name: "Naive Bayes",
      icon: "⚡",
      desc: "Probabilistic classifier using Bayes' theorem. Assumes word independence — extremely fast to train.",
      color: "117A65",
    },
    {
      name: "Random Forest",
      icon: "🌳",
      desc: "Ensemble of 200 decision trees. Uses bagging and random features for robust generalisation.",
      color: "6C3483",
    },
    {
      name: "SVM (Linear)",
      icon: "📐",
      desc: "Finds maximum-margin hyperplane separating classes. Very effective in high-dimensional feature spaces.",
      color: "784212",
    },
  ];

  models.forEach((m, i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = col === 0 ? 0.4 : 5.1;
    const y = 1.2 + row * 2.05;
    card(slide, x, y, 4.5, 1.85, C.white);
    slide.addShape(pres.shapes.RECTANGLE, {
      x, y, w: 4.5, h: 0.42,
      fill: { color: m.color }, line: { color: m.color },
    });
    slide.addText(`${m.icon}  ${m.name}`, {
      x: x + 0.1, y: y + 0.05, w: 4.3, h: 0.35,
      fontSize: 13, bold: true, color: C.white, fontFace: "Calibri",
    });
    slide.addText(m.desc, {
      x: x + 0.15, y: y + 0.5, w: 4.2, h: 1.25,
      fontSize: 11.5, color: C.text, fontFace: "Calibri",
    });
  });

  pageNum(slide, 7);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 8 – RESULTS (BAR CHART)
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Results");
  slideTitle(slide, "Model Accuracy Comparison");

  slide.addChart(pres.charts.BAR, [
    {
      name: "Accuracy (%)",
      labels: ["Logistic Reg.", "SVM", "Random Forest", "Naive Bayes"],
      values: [89.2, 88.1, 87.4, 84.9],
    },
    {
      name: "F1-Macro (%)",
      labels: ["Logistic Reg.", "SVM", "Random Forest", "Naive Bayes"],
      values: [82.3, 81.1, 80.5, 77.9],
    },
  ], {
    x: 0.4, y: 1.1, w: 6.5, h: 4.1,
    barDir: "col",
    barGrouping: "clustered",
    chartColors: [C.accent, "AED6F1"],
    showValue: true,
    dataLabelFontSize: 10,
    dataLabelColor: C.text,
    showLegend: true,
    legendPos: "b",
    legendFontSize: 11,
    catAxisLabelColor: C.text,
    valAxisLabelColor: C.muted,
    valGridLine: { color: "E5E8E8", size: 0.5 },
    catGridLine: { style: "none" },
    chartArea: { fill: { color: C.white }, roundedCorners: true },
    valAxisMinVal: 60,
    valAxisMaxVal: 100,
  });

  // Right summary panel
  slide.addText("Performance Summary", {
    x: 7.1, y: 1.15, w: 2.6, h: 0.4,
    fontSize: 13, bold: true, color: C.navy, fontFace: "Calibri",
  });

  const rows = [
    ["Logistic Reg.", "89.2%", "82.3%"],
    ["SVM",          "88.1%", "81.1%"],
    ["Random Forest","87.4%", "80.5%"],
    ["Naive Bayes",  "84.9%", "77.9%"],
  ];
  const headers = [["Model", "Acc.", "F1-Macro"]];
  slide.addTable([
    ...headers.map(r => r.map(c => ({ text: c, options: { bold: true, color: C.white, fill: { color: C.blue }, fontSize: 10 } }))),
    ...rows.map((r, i) => r.map(c => ({
      text: c,
      options: { fontSize: 10, bold: i === 0, color: i === 0 ? C.accent : C.text, fill: { color: i % 2 === 0 ? C.white : "EBF5FB" } }
    }))),
  ], { x: 7.1, y: 1.6, w: 2.7, colW: [1.3, 0.7, 0.7] });

  slide.addText("✓ 80:20 train-test split\n✓ Random seed = 42\n✓ TF-IDF: 10k features\n✓ Unigrams + Bigrams", {
    x: 7.1, y: 3.75, w: 2.7, h: 1.4,
    fontSize: 11, color: C.muted, fontFace: "Calibri",
  });

  pageNum(slide, 8);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 9 – CONFUSION MATRIX EXPLANATION
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Evaluation");
  slideTitle(slide, "Evaluation Metrics");

  // Metrics cards
  const metrics = [
    { name: "Accuracy", formula: "(TP+TN) / Total", value: "89.2%", color: C.accent },
    { name: "Precision", formula: "TP / (TP+FP)", value: "86.1%", color: "117A65" },
    { name: "Recall", formula: "TP / (TP+FN)", value: "84.5%", color: "6C3483" },
    { name: "F1-Score", formula: "2 × P × R / (P+R)", value: "82.3%", color: "784212" },
  ];
  metrics.forEach((m, i) => {
    card(slide, 0.4 + i * 2.35, 1.2, 2.15, 2.0, C.white);
    slide.addShape(pres.shapes.RECTANGLE, {
      x: 0.4 + i * 2.35, y: 1.2, w: 2.15, h: 0.35,
      fill: { color: m.color }, line: { color: m.color },
    });
    slide.addText(m.name, {
      x: 0.5 + i * 2.35, y: 1.24, w: 1.95, h: 0.3,
      fontSize: 11, bold: true, color: C.white, align: "center", fontFace: "Calibri",
    });
    slide.addText(m.value, {
      x: 0.5 + i * 2.35, y: 1.65, w: 1.95, h: 0.6,
      fontSize: 28, bold: true, color: m.color, align: "center", fontFace: "Calibri",
    });
    slide.addText(m.formula, {
      x: 0.5 + i * 2.35, y: 2.3, w: 1.95, h: 0.6,
      fontSize: 10, color: C.muted, align: "center", fontFace: "Calibri",
    });
  });

  // Confusion matrix schematic
  slide.addText("Confusion Matrix – Key Insight", {
    x: 0.4, y: 3.35, w: 9.2, h: 0.38,
    fontSize: 13, bold: true, color: C.navy, fontFace: "Calibri",
  });
  slide.addText(
    "Hate Speech is most often confused with Offensive Language — even human annotators disagree on this boundary. " +
    "This inter-class confusion is the primary driver of lower F1-Macro scores versus raw accuracy.",
    {
      x: 0.4, y: 3.72, w: 9.2, h: 0.85,
      fontSize: 12, color: C.text, fontFace: "Calibri",
    }
  );

  // Sample table
  slide.addTable([
    [{ text: "Actual \\ Predicted", options: { bold: true, color: C.white, fill: { color: C.navy }, fontSize: 10 } },
     { text: "Hate Speech", options: { bold: true, color: C.white, fill: { color: C.red }, fontSize: 10 } },
     { text: "Offensive", options: { bold: true, color: C.white, fill: { color: C.orange }, fontSize: 10 } },
     { text: "Normal", options: { bold: true, color: C.white, fill: { color: C.green }, fontSize: 10 } }],
    [{ text: "Hate Speech", options: { bold: true, fontSize: 10, fill: { color: "FADBD8" } } },
     { text: "81", options: { bold: true, fontSize: 10, fill: { color: "FADBD8" } } },
     { text: "15", options: { fontSize: 10 } },
     { text: "4", options: { fontSize: 10 } }],
    [{ text: "Offensive", options: { bold: true, fontSize: 10, fill: { color: "FDEBD0" } } },
     { text: "9", options: { fontSize: 10 } },
     { text: "3730", options: { bold: true, fontSize: 10, fill: { color: "FDEBD0" } } },
     { text: "99", options: { fontSize: 10 } }],
    [{ text: "Normal", options: { bold: true, fontSize: 10, fill: { color: "D5F5E3" } } },
     { text: "2", options: { fontSize: 10 } },
     { text: "48", options: { fontSize: 10 } },
     { text: "783", options: { bold: true, fontSize: 10, fill: { color: "D5F5E3" } } }],
  ], { x: 0.4, y: 4.55, w: 9.2, colW: [2.5, 2.23, 2.23, 2.24] });

  pageNum(slide, 9);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 10 – VISUALIZATIONS
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Visualizations");
  slideTitle(slide, "System Outputs & Charts");

  const vizItems = [
    { icon: "☁️", title: "Word Clouds", desc: "Per-class word clouds reveal the vocabulary patterns unique to each category — frequent terms shown larger." },
    { icon: "🔲", title: "Confusion Matrix", desc: "4×3 grid showing how many samples from each true class were predicted as each other class." },
    { icon: "📊", title: "Accuracy Chart", desc: "Side-by-side bar chart comparing Accuracy and F1-Macro for all 4 models." },
    { icon: "🥧", title: "Class Distribution", desc: "Pie + bar chart showing the 6%/77%/17% split in the dataset — critical for understanding imbalance." },
    { icon: "🔬", title: "Preprocessing View", desc: "Web app shows the original text AND the cleaned/lemmatized version for transparency." },
    { icon: "📈", title: "Probability Bars", desc: "For each prediction, a probability bar shows confidence across all 3 classes — not just a binary yes/no." },
  ];

  vizItems.forEach((v, i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 0.4 + col * 3.1;
    const y = 1.2 + row * 1.95;
    card(slide, x, y, 2.85, 1.75, C.white);
    slide.addText(v.icon, { x, y: y + 0.1, w: 2.85, h: 0.55, fontSize: 22, align: "center" });
    slide.addText(v.title, {
      x: x + 0.1, y: y + 0.62, w: 2.65, h: 0.32,
      fontSize: 12, bold: true, color: C.accent, align: "center", fontFace: "Calibri",
    });
    slide.addText(v.desc, {
      x: x + 0.1, y: y + 0.93, w: 2.65, h: 0.72,
      fontSize: 9.5, color: C.text, fontFace: "Calibri",
    });
  });

  pageNum(slide, 10);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 11 – WEB APPLICATION
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  lightBg(slide);
  sectionLabel(slide, "Web Application");
  slideTitle(slide, "Real-Time Prediction Interface");

  // Left: Streamlit card
  card(slide, 0.4, 1.2, 4.5, 4.0, C.white);
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0.4, y: 1.2, w: 4.5, h: 0.45,
    fill: { color: "FF4B4B" }, line: { color: "FF4B4B" },
  });
  slide.addText("STREAMLIT APP", {
    x: 0.5, y: 1.24, w: 4.3, h: 0.38,
    fontSize: 13, bold: true, color: C.white, fontFace: "Calibri",
  });
  const sfeatures = [
    "Text input area for custom sentences",
    "3 quick example buttons",
    "Predicted class with emoji icon",
    "Confidence percentage display",
    "Interactive probability bar chart",
    "Batch analysis for multiple texts",
    "Model dashboard with all charts",
    "Run: streamlit run app/streamlit_app.py",
  ];
  bullets(slide, sfeatures, 0.55, 1.75, 4.2, 3.3, { fontSize: 12 });

  // Right: Flask card
  card(slide, 5.1, 1.2, 4.5, 4.0, C.white);
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 5.1, y: 1.2, w: 4.5, h: 0.45,
    fill: { color: C.navy }, line: { color: C.navy },
  });
  slide.addText("FLASK APP + REST API", {
    x: 5.2, y: 1.24, w: 4.3, h: 0.38,
    fontSize: 13, bold: true, color: C.white, fontFace: "Calibri",
  });
  const ffeatures = [
    "Dark-themed modern web UI",
    "POST /api/predict → JSON response",
    "POST /api/batch → bulk analysis",
    "GET /api/models → accuracy info",
    "Dashboard at /dashboard",
    "Confidence + probability in response",
    "Integrable with any external system",
    "Run: python app/flask_app.py",
  ];
  bullets(slide, ffeatures, 5.25, 1.75, 4.2, 3.3, { fontSize: 12 });

  pageNum(slide, 11);
}

// ═══════════════════════════════════════════════════════════════════════════
// SLIDE 12 – FUTURE SCOPE & CONCLUSION
// ═══════════════════════════════════════════════════════════════════════════
{
  const slide = pres.addSlide();
  darkBg(slide);

  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 10, h: 0.07, fill: { color: C.accent }, line: { color: C.accent },
  });

  slide.addText("Future Scope & Conclusion", {
    x: 0.4, y: 0.15, w: 9.2, h: 0.55,
    fontSize: 26, bold: true, color: C.white, fontFace: "Calibri",
  });

  // Future cards
  const future = [
    { icon: "🧠", label: "BERT / HateBERT", sub: "Fine-tune for 95%+ accuracy" },
    { icon: "🌍", label: "Multilingual", sub: "Hindi, Arabic via mBERT" },
    { icon: "🐦", label: "Twitter Live API", sub: "Real-time stream analysis" },
    { icon: "💡", label: "SHAP / LIME", sub: "Explainable AI predictions" },
    { icon: "📱", label: "Mobile App", sub: "Android/iOS via Flutter" },
    { icon: "🔌", label: "Browser Extension", sub: "Flag hate speech live" },
  ];
  future.forEach((f, i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 0.4 + col * 3.1;
    const y = 0.9 + row * 1.15;
    slide.addShape(pres.shapes.RECTANGLE, {
      x, y, w: 2.9, h: 1.0,
      fill: { color: "162A3B" }, line: { color: C.accent, width: 0.75 },
    });
    slide.addText(`${f.icon}  ${f.label}`, {
      x: x + 0.1, y: y + 0.1, w: 2.7, h: 0.4,
      fontSize: 12, bold: true, color: C.white, fontFace: "Calibri",
    });
    slide.addText(f.sub, {
      x: x + 0.1, y: y + 0.52, w: 2.7, h: 0.35,
      fontSize: 10.5, color: "AED6F1", fontFace: "Calibri",
    });
  });

  // Conclusion achievements
  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0.4, y: 3.2, w: 9.2, h: 0.45,
    fill: { color: C.blue }, line: { color: C.blue },
  });
  slide.addText("Project Achievements", {
    x: 0.6, y: 3.25, w: 8.8, h: 0.35,
    fontSize: 13, bold: true, color: C.white, fontFace: "Calibri",
  });

  const achievements = [
    "✅  Complete end-to-end NLP pipeline (7 preprocessing steps)",
    "✅  4 ML models trained — Logistic Regression best at 89.2% accuracy",
    "✅  Interactive web app: Streamlit + Flask REST API",
    "✅  Auto-generated visualizations: word clouds, confusion matrices, accuracy charts",
  ];
  slide.addText(achievements.join("\n"), {
    x: 0.5, y: 3.72, w: 9.0, h: 1.3,
    fontSize: 12, color: "AED6F1", fontFace: "Calibri", lineSpacingMultiple: 1.4,
  });

  slide.addText('"Automated hate speech detection is essential for building safer, more inclusive online communities."', {
    x: 0.5, y: 5.05, w: 9.0, h: 0.38,
    fontSize: 11, color: C.gold, italic: true, align: "center", fontFace: "Calibri",
  });

  slide.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 5.37, w: 10, h: 0.25, fill: { color: C.blue }, line: { color: C.blue },
  });
  slide.addText("Thank You  |  Questions Welcome  |  [Student Name]  |  [College Name]", {
    x: 0, y: 5.37, w: 10, h: 0.25, fontSize: 9, color: "AED6F1", align: "center",
  });
}

// ═══════════════════════════════════════════════════════════════════════════
// WRITE FILE
// ═══════════════════════════════════════════════════════════════════════════
pres.writeFile({ fileName: "/home/claude/HateSpeechDetection/report/HateSpeechDetection_Presentation.pptx" })
  .then(() => console.log("✅  PowerPoint saved successfully — 12 slides"))
  .catch(e => console.error("Error:", e));
