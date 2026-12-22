#!/usr/bin/env node
"use strict";

/*
 * Section vocabulary vs saved line-shape overlap.
 *
 * Preregistration was committed before this run:
 * outputs/diagnostic/section-word-vs-shape-prereg-2026-12-22.md
 * plus its amendment. The script does not reclassify shapes. It joins the
 * previously saved line-shape field to the exact BPS-1 corpus lines.
 *
 * Usage from repository root:
 * node outputs/diagnostic/section-word-vs-shape-2026-12-22.js
 *
 * Optional:
 * node ... [manuscript] [saved-line-shapes.csv] [output.json] [output.csv]
 */
const fs = require("node:fs");
const crypto = require("node:crypto");

const INPUT = process.argv[2] || "inputs/ZL3b-n.txt";
const SHAPES = process.argv[3] ||
  "outputs/2026-12-22-line-template/results/line-shapes.csv";
const OUT_JSON = process.argv[4] ||
  "outputs/diagnostic/section-word-vs-shape-results-2026-12-22.json";
const OUT_CSV = process.argv[5] ||
  "outputs/diagnostic/section-word-vs-shape-pairs-2026-12-22.csv";

const INPUT_SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc";
const INPUT_BYTES = 411671;
const SHAPE_SHA = "4de8ebd193be8ffc3ee8eb692213aedd94f71577133bcfdef283bef22dbc67fc";
const EXPECTED = {
  A: { lines: 1380, words: 10195 },
  B: { lines: 2277, words: 21905 },
  UNKNOWN: { lines: 33, words: 296 }
};
const REPS = 200;
const SEED = 20261222;

// Exact section-name normalization from line_template-e8d9a2d5.py
// and context_test-c51d36e4.py. Zodiac labels map to astronomical.
const SECMAP = {
  "herbal": "herbal",
  "biological": "biological",
  "pharmaceutical": "pharmaceutical",
  "phamaceutical": "pharmaceutical",
  "cosmological": "cosmological",
  "astronomical": "astronomical",
  "text only / stars": "text-only",
  "text only/ stars": "text-only",
  "text only  / stars": "text-only",
  "text only": "text-only"
};
const ZODIAC = new Set([
  "pisces", "aries (dark)", "aries (light)", "taurus (light)",
  "taurus (dark)", "gemini", "cancer", "leo", "virgo", "libra",
  "scorpius", "sagittarius"
]);

function sha256(buf) {
  return crypto.createHash("sha256").update(buf).digest("hex");
}
function stop(message) {
  throw new Error("STOP: " + message);
}
function cleanWords(body) {
  let b = body
    .replace(/\[([^:\]]*):[^\]]*\]/g, "$1")
    .replace(/\{[^}]*\}/g, "")
    .replace(/<[^>]*>/g, "")
    .replace(/@\d+;?/g, "")
    .replace(/\d+/g, "");
  b = b.replace(/[.,\-]/g, " ");
  b = b.replace(/[!?;:'"()\[\]{}%$&*+=_\/\\|~^#]/g, "");
  return b.trim().split(/\s+/).filter(Boolean);
}
function parseCsv(text) {
  const records = [];
  let row = [], field = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') {
        field += '"'; i++;
      } else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n") {
      row.push(field.replace(/\r$/, ""));
      records.push(row); row = []; field = "";
    } else field += c;
  }
  if (field.length || row.length) {
    row.push(field.replace(/\r$/, ""));
    records.push(row);
  }
  const header = records.shift();
  return records.filter(r => r.length).map(r =>
    Object.fromEntries(header.map((h, i) => [h, r[i] ?? ""]))
  );
}
function mulberry32(seed) {
  return function() {
    let t = seed += 0x6D2B79F5;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function mean(values) {
  return values.reduce((s, x) => s + x, 0) / values.length;
}
function percentile(sorted, p) {
  return sorted[Math.floor(p * sorted.length)];
}
function rankAverage(values) {
  const order = values.map((value, index) => ({ value, index }))
    .sort((a, b) => a.value - b.value);
  const ranks = Array(values.length);
  for (let i = 0; i < order.length;) {
    let j = i + 1;
    while (j < order.length && order[j].value === order[i].value) j++;
    const rank = (i + 1 + j) / 2;
    for (let k = i; k < j; k++) ranks[order[k].index] = rank;
    i = j;
  }
  return ranks;
}
function pearson(x, y) {
  const mx = mean(x), my = mean(y);
  let xy = 0, xx = 0, yy = 0;
  for (let i = 0; i < x.length; i++) {
    const dx = x[i] - mx, dy = y[i] - my;
    xy += dx * dy; xx += dx * dx; yy += dy * dy;
  }
  return xx && yy ? xy / Math.sqrt(xx * yy) : null;
}
function pairStats(sections, sets) {
  const pairs = [];
  for (let i = 0; i < sections.length; i++) {
    for (let j = i + 1; j < sections.length; j++) {
      const s1 = sections[i], s2 = sections[j];
      const A = sets.get(s1), B = sets.get(s2);
      let intersection = 0;
      for (const value of A) if (B.has(value)) intersection++;
      const union = A.size + B.size - intersection;
      pairs.push({
        section1: s1, section2: s2,
        n1: A.size, n2: B.size,
        intersection, union,
        jaccard: union ? intersection / union : 0
      });
    }
  }
  return pairs;
}

// ---- Frozen input checks
const inputBytes = fs.readFileSync(INPUT);
const shapeBytes = fs.readFileSync(SHAPES);
const inputHash = sha256(inputBytes);
const shapeHash = sha256(shapeBytes);
if (inputBytes.length !== INPUT_BYTES || inputHash !== INPUT_SHA) {
  stop("ZL3b input bytes/hash do not match the preregistered source");
}
if (shapeHash !== SHAPE_SHA) {
  stop("saved line-shapes.csv hash does not match the preregistered source");
}

// ---- Parse the same A/B BPS corpus as records-split-ab
const text = inputBytes.toString("utf8");
const pageMeta = new Map();
const rows = [];
let currentSection = null;
let pendingPageComment = false;
for (const line of text.split(/\r?\n/)) {
  if (line.startsWith("#")) {
    const comment = line.slice(1).trim();
    if (/^page\s+\d+/i.test(comment)) {
      pendingPageComment = true;
      continue;
    }
    if (pendingPageComment) {
      const normalized = comment.toLowerCase();
      if (Object.hasOwn(SECMAP, normalized)) {
        currentSection = SECMAP[normalized];
      } else if (ZODIAC.has(normalized)) {
        currentSection = "astronomical";
      }
      pendingPageComment = false;
    }
    continue;
  }
  pendingPageComment = false;
  const m = line.match(/^<([^>]+)>\s*(.*)$/);
  if (!m) continue;
  const tag = m[1], body = m[2];
  if (!tag.includes(",")) {
    const lm = body.match(/\$L=([A-Za-z?])/);
    pageMeta.set(tag, { L: lm ? lm[1] : null });
    continue;
  }
  const parts = tag.split(",");
  if (parts.length < 2) continue;
  const locus = parts[0], type = parts[1].split(",")[0];
  if (type !== "@P0" && type !== "+P0") continue;
  const words = cleanWords(body);
  if (words.length < 4) continue;
  const page = locus.split(".")[0];
  const L = (pageMeta.get(page) || {}).L;
  const currier = L === "A" || L === "B" ? L : "UNKNOWN";
  rows.push({
    locus, tag: locus + "," + type, page, type, currier,
    section: currentSection, words
  });
}

// ---- Join previously saved shapes by exact locus; do not reclassify them
const savedShapes = parseCsv(shapeBytes.toString("utf8"));
const shapeByTag = new Map(savedShapes.map(r => [r.tag, r]));
const joinErrors = [];
for (const row of rows) {
  const saved = shapeByTag.get(row.tag);
  if (!saved) {
    joinErrors.push({ tag: row.tag, reason: "missing saved shape" });
    continue;
  }
  const expectedLang = row.currier === "UNKNOWN" ? "" : row.currier;
  if ((saved.lang || "") !== expectedLang ||
      (saved.section || null) !== (row.section || null)) {
    joinErrors.push({ tag: row.tag, reason: "Currier/section mismatch" });
  }
}
if (joinErrors.length) stop("saved-shape join failures: " + JSON.stringify(joinErrors.slice(0, 5)));

const corpusChecks = {};
for (const currier of ["A", "B", "UNKNOWN"]) {
  const subset = rows.filter(r => r.currier === currier);
  corpusChecks[currier] = {
    lines: subset.length,
    words: subset.reduce((n, r) => n + r.words.length, 0)
  };
  if (subset.length !== EXPECTED[currier].lines ||
      corpusChecks[currier].words !== EXPECTED[currier].words) {
    stop(currier + " row/word totals do not match the records-split source");
  }
}

// ---- Section-level metrics, independently for A and B
const rng = mulberry32(SEED);
const groups = {};
for (const currier of ["A", "B"]) {
  const subset = rows.filter(r => r.currier === currier && r.section);
  const sections = [...new Set(subset.map(r => r.section))].sort();
  if (sections.length < 2) stop(currier + " has fewer than two assigned sections");

  const wordTokens = new Map();
  const wordSets = new Map();
  const shapeSets = new Map();
  const sectionInfo = [];
  for (const section of sections) {
    const sectionRows = subset.filter(r => r.section === section);
    const tokens = sectionRows.flatMap(r => r.words);
    const shapeSet = new Set(sectionRows.map(r => shapeByTag.get(r.tag).shape));
    wordTokens.set(section, tokens);
    wordSets.set(section, new Set(tokens));
    shapeSets.set(section, shapeSet);
    sectionInfo.push({
      section, lines: sectionRows.length, word_tokens: tokens.length,
      word_types: wordSets.get(section).size,
      shape_lines: sectionRows.length, shape_types: shapeSet.size
    });
  }

  const wordPairs = pairStats(sections, wordSets);
  const shapePairs = pairStats(sections, shapeSets);
  if (wordPairs.length !== shapePairs.length) stop("word/shape pair count mismatch");
  const shapePairMap = new Map(shapePairs.map(p =>
    [p.section1 + "|" + p.section2, p]
  ));
  const pairs = wordPairs.map(p => {
    const shape = shapePairMap.get(p.section1 + "|" + p.section2);
    return {
      section1: p.section1, section2: p.section2,
      word_types_1: p.n1, word_types_2: p.n2,
      word_intersection: p.intersection, word_union: p.union,
      word_jaccard: p.jaccard,
      shape_types_1: shape.n1, shape_types_2: shape.n2,
      shape_intersection: shape.intersection, shape_union: shape.union,
      shape_jaccard: shape.jaccard
    };
  });
  const wordValues = pairs.map(p => p.word_jaccard);
  const shapeValues = pairs.map(p => p.shape_jaccard);
  const wordRanks = rankAverage(wordValues);
  const shapeRanks = rankAverage(shapeValues);
  const wordOrder = pairs.map((p, i) => ({
    pair: p.section1 + "|" + p.section2,
    jaccard: p.word_jaccard, rank_ascending: wordRanks[i]
  })).sort((a, b) => b.jaccard - a.jaccard || a.pair.localeCompare(b.pair));
  const shapeOrder = pairs.map((p, i) => ({
    pair: p.section1 + "|" + p.section2,
    jaccard: p.shape_jaccard, rank_ascending: shapeRanks[i]
  })).sort((a, b) => b.jaccard - a.jaccard || a.pair.localeCompare(b.pair));

  // Token-occurrence shuffle: preserve each section's original word-token size.
  const pool = sections.flatMap(s => wordTokens.get(s));
  const sizes = sections.map(s => wordTokens.get(s).length);
  const nullMeans = [];
  for (let rep = 0; rep < REPS; rep++) {
    const shuffled = pool.slice();
    for (let i = shuffled.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
    }
    const nullSets = new Map();
    let offset = 0;
    for (let i = 0; i < sections.length; i++) {
      nullSets.set(sections[i], new Set(shuffled.slice(offset, offset + sizes[i])));
      offset += sizes[i];
    }
    nullMeans.push(mean(pairStats(sections, nullSets).map(p => p.jaccard)));
  }
  const sortedNull = nullMeans.slice().sort((a, b) => a - b);
  const observed = mean(wordValues);
  const min = sortedNull[0], max = sortedNull[sortedNull.length - 1];
  const kill = !(observed < min); // preregistered strict-below-min condition
  groups[currier] = {
    lines: subset.length,
    word_tokens: pool.length,
    sections: sectionInfo,
    pair_count: pairs.length,
    pairs,
    word_mean_pairwise_jaccard: observed,
    shape_mean_pairwise_jaccard: mean(shapeValues),
    word_minus_shape_mean_jaccard: observed - mean(shapeValues),
    stronger_separation: observed < mean(shapeValues) ? "words" :
      (observed > mean(shapeValues) ? "shapes" : "equal"),
    pearson_word_vs_shape: pearson(wordValues, shapeValues),
    spearman_word_vs_shape: pearson(wordRanks, shapeRanks),
    same_pair_order: wordOrder.map(x => x.pair).join(";") ===
      shapeOrder.map(x => x.pair).join(";"),
    word_order: wordOrder,
    shape_order: shapeOrder,
    shuffle: {
      reps: REPS, seed: SEED,
      min, p5: percentile(sortedNull, 0.05),
      median: sortedNull[100], p95: percentile(sortedNull, 0.95), max,
      p_low: (1 + nullMeans.filter(x => x <= observed).length) / (REPS + 1),
      p_high: (1 + nullMeans.filter(x => x >= observed).length) / (REPS + 1),
      null_mean_pairwise_jaccard: nullMeans,
      observed,
      kill_condition: "KILL unless observed < min(null); equality or any larger value kills word-level separation claim",
      kill
    }
  };
}

const lineTemplateResultPath =
  "outputs/2026-12-22-line-template/results/line_template-results.json";
const lineTemplateResult = JSON.parse(fs.readFileSync(lineTemplateResultPath, "utf8"));
const historicalShapeReference = {
  source: lineTemplateResultPath,
  remeasured: false,
  line_share_global: lineTemplateResult.sections.line_share_global,
  shuffle_median: lineTemplateResult.sections.control.line_share_global_median,
  shuffle_p95: lineTemplateResult.sections.control.line_share_global_p95,
  p_low: lineTemplateResult.sections.control.p_low,
  mean_pairwise_jaccard: lineTemplateResult.sections.mean_pairwise_jaccard,
  mean_pairwise_jaccard_shuffle_median:
    lineTemplateResult.sections.control.mean_pairwise_jaccard_median,
  mean_pairwise_jaccard_shuffle_p95:
    lineTemplateResult.sections.control.mean_pairwise_jaccard_p95
};

const output = {
  diagnostic_only: true,
  preregistered: true,
  preregistration: "outputs/diagnostic/section-word-vs-shape-prereg-2026-12-22.md",
  source: {
    manuscript: INPUT, bytes: inputBytes.length, sha256: inputHash,
    saved_shapes: SHAPES, saved_shapes_sha256: shapeHash,
    line_template_reference: lineTemplateResultPath
  },
  method: {
    corpus: "same BPS-1 @P0/+P0, >=4-cleaned-words corpus as records-split-ab",
    currier: "page-header $L=A/B; UNKNOWN excluded from both",
    section_mapping: "page comments; exact SECMAP/ZODIAC from line-template-e8d9a2d5.py",
    words: "set of distinct cleaned word types per section",
    shapes: "set of precomputed line-shape strings from line-shapes.csv, exact-locus joined",
    similarity: "pairwise Jaccard = intersection / union",
    shuffle: "200 token-occurrence shuffles per Currier; section word-token sizes fixed",
    seed: SEED
  },
  checks: {
    corpus: corpusChecks,
    saved_shape_rows: savedShapes.length,
    exact_locus_shape_matches: rows.length,
    join_failures: joinErrors.length,
    sections_without_mapping: Object.fromEntries(["A", "B", "UNKNOWN"].map(c => {
      const r = rows.filter(x => x.currier === c);
      return [c, {
        lines: r.filter(x => !x.section).length,
        words: r.filter(x => !x.section).reduce((n, x) => n + x.words.length, 0)
      }];
    }))
  },
  historical_shape_reference_not_remeasured: historicalShapeReference,
  groups
};

fs.mkdirSync(require("node:path").dirname(OUT_JSON), { recursive: true });
fs.mkdirSync(require("node:path").dirname(OUT_CSV), { recursive: true });
fs.writeFileSync(OUT_JSON, JSON.stringify(output, null, 2) + "\n", "utf8");

const columns = [
  "currier", "section1", "section2",
  "word_types_1", "word_types_2", "word_intersection", "word_union", "word_jaccard",
  "shape_types_1", "shape_types_2", "shape_intersection", "shape_union", "shape_jaccard"
];
const csvEscape = value => {
  const s = value === undefined || value === null ? "" : String(value);
  return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
};
const csvLines = [columns.join(",")];
for (const currier of ["A", "B"]) {
  for (const pair of groups[currier].pairs) {
    csvLines.push(columns.map(c => csvEscape(
      c === "currier" ? currier : pair[c]
    )).join(","));
  }
}
fs.writeFileSync(OUT_CSV, csvLines.join("\n") + "\n", "utf8");

for (const currier of ["A", "B"]) {
  const g = groups[currier];
  process.stdout.write(
    currier + ": words mean J=" + g.word_mean_pairwise_jaccard.toFixed(8) +
    " | shapes mean J=" + g.shape_mean_pairwise_jaccard.toFixed(8) +
    " | null min=" + g.shuffle.min.toFixed(8) +
    " p_low=" + g.shuffle.p_low.toFixed(6) +
    " kill=" + g.shuffle.kill + "\n"
  );
}
process.stdout.write("results: " + OUT_JSON + "\npairs: " + OUT_CSV + "\n");
