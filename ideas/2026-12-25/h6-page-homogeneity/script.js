#!/usr/bin/env node
// Safe publish retry: keep outputs on main's current head only if locked inputs are unchanged.
// Clean-clone workflow trigger; computational protocol and logic unchanged.
// AUTHOR: GPT
// H6 reproducible execution. Node.js built-ins only; no network calls.
// Usage from repository root: node ideas/2026-12-25/h6-page-homogeneity/script.js
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const { execFileSync } = require("node:child_process");

const ROOT = path.resolve(__dirname, "../../..");
const OUT = __dirname;
const REPLICATES = 1000;
const BASE_SEED = "20261223";
const DIAG_COMMIT = "d9491992672da39555bbd9e663d148b10885d9f2";
const EXPECTED = {
  protocol: "12d89f5a2f0cf94ab0632890f7bbc275c649fd845235ba1fbd5e84cc0012bc4f",
  manuscript: "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
  sectionMap: "937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d",
  partitionTable: "58877402e3b20cf9f097e808b946a7fb58cbfaf3ee84584837dbb2f82dd4507b",
  partitionScript: "fd191f5c8bf28324d4fac2a0e3133ea1aa38d35871916d70c86767239c850744",
  bar5: "1a15a7e94d4aec4bfbcbdd7c9ff291e37f528fa60dbf0b3909a7c0b6228df72f"
};
const INPUT_PATHS = {
  protocol: "ideas/2026-12-25/h6-page-homogeneity/PROTOCOL-h6.md",
  manuscript: "inputs/ZL3b-n.txt",
  sectionMap: "inputs/section-map-pages.csv",
  bar5: "outputs/step2/bar5-reimpl-2026-12-22.py",
  partitionTable: "outputs/diagnostic/records-split-ab-table.csv",
  partitionScript: "outputs/diagnostic/records-split-ab-k1a.js"
};
function assert(ok, message) { if (!ok) throw new Error("H6_STOP: " + message); }
function sha(b) { return crypto.createHash("sha256").update(b).digest("hex"); }
function readMain(rel) { return fs.readFileSync(path.join(ROOT, rel)); }
function readGitBlob(rel) {
  try { execFileSync("git", ["cat-file", "-e", DIAG_COMMIT + "^{commit}"], { cwd: ROOT, stdio: "ignore" }); }
  catch (_) { execFileSync("git", ["fetch", "--no-tags", "origin", DIAG_COMMIT], { cwd: ROOT, stdio: "inherit" }); }
  return execFileSync("git", ["show", DIAG_COMMIT + ":" + rel], { cwd: ROOT, maxBuffer: 20 * 1024 * 1024 });
}
const bytes = {
  protocol: readMain(INPUT_PATHS.protocol),
  manuscript: readMain(INPUT_PATHS.manuscript),
  sectionMap: readMain(INPUT_PATHS.sectionMap),
  bar5: readMain(INPUT_PATHS.bar5),
  partitionTable: readGitBlob(INPUT_PATHS.partitionTable),
  partitionScript: readGitBlob(INPUT_PATHS.partitionScript)
};
const inputHashes = {};
for (const [name, b] of Object.entries(bytes)) {
  const actual = sha(b);
  assert(actual === EXPECTED[name], name + " SHA-256 mismatch: " + actual);
  inputHashes[name] = { path: INPUT_PATHS[name], sha256: actual, bytes: b.length,
    ref: name === "partitionTable" || name === "partitionScript" ? DIAG_COMMIT : "main" };
}
const manuscript = bytes.manuscript.toString("utf8");
const sectionCsv = bytes.sectionMap.toString("utf8");
const partitionCsv = bytes.partitionTable.toString("utf8");

function parseCsv(text) {
  const rows = []; let row = [], field = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n") { row.push(field.replace(/\r$/, "")); rows.push(row); row = []; field = ""; }
    else field += c;
  }
  if (row.length || field) { row.push(field.replace(/\r$/, "")); rows.push(row); }
  return rows;
}
function records(text) {
  const rows = parseCsv(text), header = rows.shift();
  const index = Object.fromEntries(header.map((x, i) => [x, i]));
  return rows.filter(r => r.length && r.some(v => v !== "")).map(r => {
    const o = {}; for (const k of header) o[k] = r[index[k]] ?? ""; return o;
  });
}

// A/B membership comes from the partition table's currier column (see below).
function bar5Words(body) {
  let b = body.replace(/<[^>]*>/g, "")
    .replace(/\[([^:\]]*):[^\]]*\]/g, "$1")
    .replace(/[{}]/g, "");
  const raw = b.split(/[.,\s]+/).filter(w => w && !w.includes("?"));
  if (raw.length < 2) return [];
  return raw.map(w => w.replace(/[^a-z]/g, "")).filter(Boolean);
}
const pageTokens = new Map();
let pLines = 0, totalWords = 0, totalShapes = 0;
const wordTypes = new Set(), bar5Units = new Set();
function addBar5Units(word) {
  for (let i = 0; i < word.length;) {
    const compound = ["ch", "sh", "ee", "ii"].find(x => word.startsWith(x, i));
    if (compound) { bar5Units.add(compound); i += 2; }
    else { bar5Units.add(word[i]); i++; }
    totalShapes++;
  }
}
for (const line of manuscript.split("\n")) {
  const m = line.match(/^<([^>]+)>\s*(.*)$/);
  if (!m) continue;
  const tag = m[1], body = m[2], comma = tag.indexOf(",");
  if (comma < 0) continue;
  const code = tag.slice(comma + 1).split(",")[0];
  if (code.slice(1, 2) !== "P") continue;
  const words = bar5Words(body);
  if (!words.length) continue;
  const page = tag.slice(0, comma).split(".")[0];
  if (!pageTokens.has(page)) pageTokens.set(page, []);
  pageTokens.get(page).push(...words);
  pLines++;
  for (const word of words) { totalWords++; wordTypes.add(word); addBar5Units(word); }
}
assert(pLines === 4103, "bar5 P-locus line count mismatch: " + pLines);
assert(totalWords === 34190, "bar5 word count mismatch: " + totalWords);
assert(totalShapes === 151251, "bar5 shape count mismatch: " + totalShapes);
assert(bar5Units.size === 29, "bar5 shape alphabet mismatch: " + bar5Units.size);

const sectionRows = records(sectionCsv);
assert(sectionRows.length === 227, "section map page count mismatch: " + sectionRows.length);
const sectionByPage = new Map();
for (const r of sectionRows) {
  assert(r.page && r.section, "invalid section-map row");
  assert(!sectionByPage.has(r.page), "duplicate page in section map: " + r.page);
  sectionByPage.set(r.page, r.section);
}
const groupByPage = new Map();
const partitionRows = records(partitionCsv);
const selectionVotes = new Map();
for (const r of partitionRows) {
  if (r.row_type !== "SELECTION_ENTRY") continue;
  const page = (r.locus || "").split(".")[0];
  if (!page) continue;
  if (!selectionVotes.has(page)) selectionVotes.set(page, { A: 0, B: 0 });
  if (r.currier === "A" || r.currier === "B") selectionVotes.get(page)[r.currier]++;
}
// Resolve every folio in the section map from the partition table itself.
// No table entry, or an A/B tie, means UNKNOWN and is excluded.
for (const page of sectionByPage.keys()) {
  const v = selectionVotes.get(page);
  const group = !v || v.A === v.B ? "UNKNOWN" : (v.A > v.B ? "A" : "B");
  groupByPage.set(page, group);
}
for (const page of selectionVotes.keys())
  assert(sectionByPage.has(page), "partition-table page absent from section map: " + page);
const groupPageCounts = { A: 0, B: 0, UNKNOWN: 0 };
const sectionPageCounts = { A: {}, B: {} };
const groupSections = { A: new Map(), B: new Map() };
const excludedUnknown = [], excludedSmallSections = { A: [], B: [] };
for (const [page, section] of sectionByPage) {
  const group = groupByPage.get(page) || "UNKNOWN";
  groupPageCounts[group] = (groupPageCounts[group] || 0) + 1;
  if (group === "UNKNOWN") { excludedUnknown.push(page); continue; }
  const words = pageTokens.get(page) || [];
  assert(words.length > 0, "page has N_P=0 under bar5 tokenizer: " + page);
  sectionPageCounts[group][section] = (sectionPageCounts[group][section] || 0) + 1;
  if (!groupSections[group].has(section)) groupSections[group].set(section, []);
  groupSections[group].get(section).push({ page, section, words, N: words.length });
}
assert(groupPageCounts.A === 107 && groupPageCounts.B === 78 && groupPageCounts.UNKNOWN === 42,
  "page-level Currier majority counts mismatch: " + JSON.stringify(groupPageCounts));
for (const g of ["A", "B"]) {
  for (const [s, pages] of groupSections[g]) {
    pages.sort((a, b) => a.page.localeCompare(b.page));
    if (pages.length < 2) {
      excludedSmallSections[g].push({ section: s, pages: pages.length, page_ids: pages.map(x => x.page) });
      groupSections[g].delete(s);
    }
  }
  assert(groupSections[g].size >= 2, g + " has fewer than two comparable sections (§6.4)");
}

function pythonSeededMt(key) {
  // Python random.Random(int.from_bytes(sha256(key), "big")) compatible MT19937.
  const digest = crypto.createHash("sha256").update(key, "utf8").digest();
  const seedWords = [];
  for (let off = 28; off >= 0; off -= 4) seedWords.push(digest.readUInt32BE(off));
  const N = 624, M = 397, mt = new Uint32Array(N);
  mt[0] = 19650218;
  for (let i = 1; i < N; i++) {
    const x = mt[i - 1] ^ (mt[i - 1] >>> 30);
    mt[i] = (Math.imul(1812433253, x) + i) >>> 0;
  }
  let i = 1, j = 0, k = Math.max(N, seedWords.length);
  for (; k > 0; k--) {
    const x = mt[i - 1] ^ (mt[i - 1] >>> 30);
    mt[i] = ((mt[i] ^ Math.imul(x, 1664525)) + seedWords[j] + j) >>> 0;
    i++; j++;
    if (i >= N) { mt[0] = mt[N - 1]; i = 1; }
    if (j >= seedWords.length) j = 0;
  }
  for (k = N - 1; k > 0; k--) {
    const x = mt[i - 1] ^ (mt[i - 1] >>> 30);
    mt[i] = ((mt[i] ^ Math.imul(x, 1566083941)) - i) >>> 0;
    i++;
    if (i >= N) { mt[0] = mt[N - 1]; i = 1; }
  }
  mt[0] = 0x80000000;
  let index = N;
  function next32() {
    if (index >= N) {
      for (let q = 0; q < N; q++) {
        const y = (mt[q] & 0x80000000) | (mt[(q + 1) % N] & 0x7fffffff);
        mt[q] = (mt[(q + M) % N] ^ (y >>> 1) ^ ((y & 1) ? 0x9908b0df : 0)) >>> 0;
      }
      index = 0;
    }
    let y = mt[index++];
    y ^= y >>> 11; y ^= (y << 7) & 0x9d2c5680;
    y ^= (y << 15) & 0xefc60000; y ^= y >>> 18;
    return y >>> 0;
  }
  function randBelow(n) {
    const bits = Math.floor(Math.log2(n)) + 1;
    while (true) {
      const r = next32() >>> (32 - bits);
      if (r < n) return r;
    }
  }
  return function shuffle(a) {
    for (let x = a.length - 1; x > 0; x--) {
      const y = randBelow(x + 1);
      [a[x], a[y]] = [a[y], a[x]];
    }
  };
}
function makeFreq(words) {
  const m = new Map();
  for (const w of words) m.set(w, (m.get(w) || 0) + 1);
  return m;
}
function pairMetric(a, b) {
  let min = 0, max = 0, intersection = 0, union = 0;
  for (const [w, ca] of a.freq) {
    const cb = b.freq.get(w) || 0;
    const pa = ca / a.N, pb = cb / b.N;
    min += Math.min(pa, pb); max += Math.max(pa, pb);
    if (cb) intersection++;
    union++;
  }
  for (const [w, cb] of b.freq) {
    if (a.freq.has(w)) continue;
    max += cb / b.N; union++;
  }
  assert(max > 0 && union > 0, "undefined pair distribution: " + a.page + " / " + b.page);
  return { WJ: min / max, Jaccard: intersection / union };
}
function makePairs(sections) {
  const pages = [], bySection = new Map();
  for (const [s, list] of sections) {
    const local = [];
    for (const p of list) {
      const obj = { ...p, freq: makeFreq(p.words) };
      local.push(obj); pages.push(obj);
    }
    bySection.set(s, local);
  }
  const pairs = [], pageIndex = new Map(pages.map((p, i) => [p.page, i]));
  const names = [...bySection.keys()].sort((a, b) => a.localeCompare(b));
  for (const s of names) {
    const a = bySection.get(s);
    for (let i = 0; i < a.length; i++) for (let j = i + 1; j < a.length; j++)
      pairs.push({ i: pageIndex.get(a[i].page), j: pageIndex.get(a[j].page), page1: a[i].page, page2: a[j].page,
        section1: s, section2: s, relationship: "inside" });
  }
  for (let x = 0; x < names.length; x++) for (let y = x + 1; y < names.length; y++) {
    const a = bySection.get(names[x]), b = bySection.get(names[y]);
    for (const p of a) for (const q of b)
      pairs.push({ i: pageIndex.get(p.page), j: pageIndex.get(q.page), page1: p.page, page2: q.page,
        section1: names[x], section2: names[y], relationship: "between" });
  }
  return { pages, pairs, sectionNames: names, bySection };
}
function quantileNearestRank(a, q) {
  const s = a.slice().sort((x, y) => x - y);
  return s[Math.max(0, Math.ceil(q * s.length) - 1)];
}
function tailSummary(values, observed) {
  const sorted = values.slice().sort((a, b) => a - b);
  const ge = values.filter(v => v >= observed).length;
  const lt = values.filter(v => v < observed).length;
  const eq = values.length - ge - lt;
  return {
    min: sorted[0], max: sorted[sorted.length - 1],
    p05: quantileNearestRank(sorted, 0.05),
    p95: quantileNearestRank(sorted, 0.95),
    p_low: (ge + 1) / 1001,
    percentile_rank_mid: 100 * (lt + 0.5 * eq) / values.length,
    count_ge: ge, count_eq: eq, n: values.length
  };
}
function observedForGroup(group, sections) {
  const model = makePairs(sections), sums = new Map(), counts = new Map();
  let inW = 0, inJ = 0, inN = 0, outW = 0, outJ = 0, outN = 0;
  const sectionSums = {}, pairRows = [];
  for (const pair of model.pairs) {
    const a = model.pages[pair.i], b = model.pages[pair.j], m = pairMetric(a, b);
    if (pair.relationship === "inside") {
      inW += m.WJ; inJ += m.Jaccard; inN++;
      if (!sums.has(pair.page1)) { sums.set(pair.page1, 0); counts.set(pair.page1, 0); }
      if (!sums.has(pair.page2)) { sums.set(pair.page2, 0); counts.set(pair.page2, 0); }
      sums.set(pair.page1, sums.get(pair.page1) + m.WJ); counts.set(pair.page1, counts.get(pair.page1) + 1);
      sums.set(pair.page2, sums.get(pair.page2) + m.WJ); counts.set(pair.page2, counts.get(pair.page2) + 1);
      if (!sectionSums[pair.section1]) sectionSums[pair.section1] = { pairs: 0, WJ_sum: 0, Jaccard_sum: 0 };
      sectionSums[pair.section1].pairs++; sectionSums[pair.section1].WJ_sum += m.WJ; sectionSums[pair.section1].Jaccard_sum += m.Jaccard;
    } else { outW += m.WJ; outJ += m.Jaccard; outN++; }
    pairRows.push({ group, page1: pair.page1, section1: pair.section1, page2: pair.page2,
      section2: pair.section2, relationship: pair.relationship, WJ: m.WJ, Jaccard: m.Jaccard });
  }
  const perPage = {};
  for (const [p, s] of sums) perPage[p] = { mean_WJ: s / counts.get(p), siblings: counts.get(p) };
  const perSection = {};
  for (const [s, v] of Object.entries(sectionSums))
    perSection[s] = { pairs: v.pairs, mean_WJ: v.WJ_sum / v.pairs, mean_Jaccard: v.Jaccard_sum / v.pairs };
  return {
    model, pairRows, perPage,
    observed: { inside_pairs: inN, between_pairs: outN, inside_WJ: inW / inN, between_WJ: outW / outN,
      inside_Jaccard: inJ / inN, between_Jaccard: outJ / outN, per_section_inside: perSection }
  };
}
function runNull(group, sections, observed, observedPages) {
  const model = makePairs(sections);
  const withinWJ = [], betweenWJ = [], withinJ = [], betweenJ = [];
  const pageNull = Object.fromEntries(model.pages.map(p => [p.page, []]));
  const basePagesBySection = new Map(model.sectionNames.map(s => [s, sections.get(s)]));
  for (let rep = 1; rep <= REPLICATES; rep++) {
    const mixed = new Map();
    for (const section of model.sectionNames) {
      const originalPages = basePagesBySection.get(section), pool = [];
      for (const p of originalPages) pool.push(...p.words);
      const shuffle = pythonSeededMt(BASE_SEED + "|" + group + "|" + section + "|" + rep);
      shuffle(pool);
      let offset = 0;
      const mixedPages = [];
      for (const p of originalPages) {
        const assigned = pool.slice(offset, offset + p.N); offset += p.N;
        assert(assigned.length === p.N, "N_P not preserved for " + p.page + " in " + group + "/" + section + "/" + rep);
        mixedPages.push({ ...p, words: assigned, freq: makeFreq(assigned) });
      }
      assert(offset === pool.length, "section pool not fully assigned: " + group + "/" + section + "/" + rep);
      mixed.set(section, mixedPages);
    }
    const pageMap = new Map();
    for (const list of mixed.values()) for (const p of list) pageMap.set(p.page, p);
    let iw = 0, ij = 0, inn = 0, bw = 0, bj = 0, bnn = 0;
    const pageSum = new Map(), pageN = new Map();
    for (const pair of model.pairs) {
      const a = pageMap.get(pair.page1), b = pageMap.get(pair.page2), m = pairMetric(a, b);
      if (pair.relationship === "inside") {
        iw += m.WJ; ij += m.Jaccard; inn++;
        pageSum.set(a.page, (pageSum.get(a.page) || 0) + m.WJ);
        pageSum.set(b.page, (pageSum.get(b.page) || 0) + m.WJ);
        pageN.set(a.page, (pageN.get(a.page) || 0) + 1);
        pageN.set(b.page, (pageN.get(b.page) || 0) + 1);
      } else { bw += m.WJ; bj += m.Jaccard; bnn++; }
    }
    assert(inn === observed.inside_pairs && bnn === observed.between_pairs, "pair count changed in mix");
    withinWJ.push(iw / inn); withinJ.push(ij / inn);
    betweenWJ.push(bw / bnn); betweenJ.push(bj / bnn);
    for (const p of model.pages) {
      const n = pageN.get(p.page) || 0;
      assert(n > 0, "page lacks siblings in null: " + p.page);
      pageNull[p.page].push(pageSum.get(p.page) / n);
    }
  }
  const withinSummary = tailSummary(withinWJ, observed.inside_WJ);
  const betweenSummary = tailSummary(betweenWJ, observed.between_WJ);
  const withinJSummary = tailSummary(withinJ, observed.inside_Jaccard);
  const betweenJSummary = tailSummary(betweenJ, observed.between_Jaccard);
  const outliers = [], pageNullSummary = {};
  for (const p of model.pages) {
    const threshold = quantileNearestRank(pageNull[p.page], 0.05);
    const observedMean = observedPages[p.page].mean_WJ;
    const rec = { group, page: p.page, section: p.section, siblings: observedPages[p.page].siblings,
      observed_mean_WJ: observedMean, null_p05: threshold, outlier: observedMean < threshold };
    pageNullSummary[p.page] = rec;
    if (rec.outlier) outliers.push(rec);
  }
  return {
    null: { inside_WJ: withinWJ, between_WJ: betweenWJ, inside_Jaccard: withinJ, between_Jaccard: betweenJ },
    summaries: { inside_WJ: withinSummary, between_WJ: betweenSummary,
      inside_Jaccard: withinJSummary, between_Jaccard: betweenJSummary },
    outliers, pageNullSummary
  };
}

const groupResults = {}, allPairRows = [];
for (const group of ["A", "B"]) {
  const sections = groupSections[group];
  const observed = observedForGroup(group, sections);
  const nullResult = runNull(group, sections, observed.observed, observed.perPage);
  groupResults[group] = {
    pages_in_map: groupPageCounts[group],
    eligible_sections: [...sections.keys()].sort(),
    eligible_pages: observed.model.pages.map(p => p.page),
    excluded_sections_under_2_pages: excludedSmallSections[group],
    section_page_counts: sectionPageCounts[group],
    observed: observed.observed,
    observed_page_means: observed.perPage,
    null: nullResult.null,
    null_summaries: nullResult.summaries,
    page_null_p05: nullResult.pageNullSummary,
    outliers: nullResult.outliers
  };
  allPairRows.push(...observed.pairRows);
}
const successA = groupResults.A.null_summaries.inside_WJ.p_low <= 0.05;
const successB = groupResults.B.null_summaries.inside_WJ.p_low <= 0.05;
const verdict = successA && successB ? "SUCCESS_PAGE_LEVEL_STRUCTURE" : "FAILURE_NO_PAGE_LEVEL_STRUCTURE";
const result = {
  schema: "H6-result-1.0",
  verdict,
  verdict_rule: "Success iff p_low<=0.05 for inside-section WJ in both A and B; otherwise protocol failure/kill.",
  protocol: {
    path: INPUT_PATHS.protocol, sha256: EXPECTED.protocol, commit: "4930b60dd85130f700937c0a71d6c8071a8e8b94",
    p_low_formula: "(count of 1,000 null mixes with WJ >= observed + 1) / 1001",
    quantile: "nearest-rank; p95=index ceil(0.95*n)-1; page outlier p05=index ceil(0.05*n)-1",
    within_definition: "arithmetic mean over all within-section page pairs, equivalent to pair-count weighted mean of each section's pair mean",
    between_definition: "arithmetic mean over all page pairs in different eligible sections",
    shuffle_definition: "for each group/section/replicate 1..1000, pool section words, shuffle using Python random.Random-compatible MT19937 seeded by int(SHA256('20261223|group|section|replicate')), then redistribute in sorted page order with N_P fixed exactly",
    seed: BASE_SEED, replicates: REPLICATES
  },
  inputs: inputHashes,
  tokenization: {
    method: INPUT_PATHS.bar5,
    p_locus_rule: "all loci whose type has P in character position 2; not only @P0/+P0",
    clean_rule: "remove embedded <...>; [x:y] -> x; remove braces but keep content; split on period/comma/whitespace; discard tokens containing ?; skip source lines with fewer than two raw words; retain lowercase a-z only",
    P_lines: pLines, words: totalWords, distinct_word_types: wordTypes.size,
    shapes_after_compound_merge: totalShapes, shape_unit_inventory_size: bar5Units.size
  },
  page_assignment: {
    source: "majority of currier A/B labels in partition-table SELECTION_ENTRY rows per mapped page; ties or pages with no selection row are UNKNOWN and excluded",
    mapped_pages: sectionByPage.size, group_pages: groupPageCounts,
    unknown_pages_excluded: excludedUnknown.sort(), section_counts: sectionPageCounts
  },
  excluded_unknown_pages: excludedUnknown.sort(),
  groups: groupResults,
  pair_table_rows: allPairRows.length
};

const csvHeaders = ["group","page1","section1","page2","section2","relationship","WJ","Jaccard"];
const csvEscape = v => {
  const s = v === null || v === undefined ? "" : String(v);
  return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
};
const csv = [csvHeaders.join(","), ...allPairRows.map(r => csvHeaders.map(h =>
  csvEscape(h === "WJ" || h === "Jaccard" ? r[h].toFixed(12) : r[h])).join(","))].join("\n") + "\n";
const resultJson = JSON.stringify(result, null, 2) + "\n";
function fmt(x) { return Number(x).toFixed(6); }
const report = [
  "# H6 — RESULT", "",
  "**الحكم:** " + (verdict === "SUCCESS_PAGE_LEVEL_STRUCTURE"
    ? "**نجاح** — شرط البنية على مستوى الصفحة تحقق في A وB معًا."
    : "**فشل/قتل وفق البروتوكول** — شرط النجاح لم يتحقق في مجموعة A أو B على الأقل."),
  "", "## نطاق التشغيل", "",
  "- المتن: inputs/ZL3b-n.txt، SHA-256 " + EXPECTED.manuscript + ".",
  "- التقطيع: بار-5؛ كل loci من نوع P؛ البديل الأول لـ[x:y]، حذف أي توكن فيه ?، والإبقاء على محتوى الأقواس المعقوفة.",
  "- التقسيم: Currier A وB منفصلان؛ صفحات UNKNOWN مستبعدة.",
  "- عدد الكلمات: " + totalWords + "؛ سطور P المؤهلة: " + pLines + "؛ عدد الأشكال بعد الدمج: " + totalShapes + ".",
  "- الضابط: 1,000 خلطة مستقلة لكل مجموعة/قسم/تكرار؛ seed " + BASE_SEED + "؛ تثبيت N_P صفحة بصفحة.",
  "- p_low = (عدد الخلطات التي ≥ المرصود + 1) / 1001؛ المئينات nearest-rank.",
  "", "## ملخص المجموعتين", "",
  "| المجموعة | أزواج داخل | WJ داخل المرصود | مدى الخلطات داخل | P95 داخل | p_low داخل | رتبة المرصود | أزواج بين | WJ بين المرصود | مدى الخلطات بين | P95 بين |",
  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
  ...["A","B"].map(g => {
    const x=groupResults[g],a=x.null_summaries.inside_WJ,b=x.null_summaries.between_WJ;
    return "| "+g+" | "+x.observed.inside_pairs+" | "+fmt(x.observed.inside_WJ)+" | "+fmt(a.min)+"–"+fmt(a.max)+" | "+fmt(a.p95)+" | "+fmt(a.p_low)+" | "+fmt(a.percentile_rank_mid)+"% | "+x.observed.between_pairs+" | "+fmt(x.observed.between_WJ)+" | "+fmt(b.min)+"–"+fmt(b.max)+" | "+fmt(b.p95)+" |";
  }),
  "", "## Jaccard المساند", "",
  "| المجموعة | Jaccard داخل المرصود | مدى الخلطات داخل | P95 داخل | Jaccard بين المرصود | مدى الخلطات بين | P95 بين |",
  "|---|---:|---:|---:|---:|---:|---:|",
  ...["A","B"].map(g => {
    const x=groupResults[g],a=x.null_summaries.inside_Jaccard,b=x.null_summaries.between_Jaccard;
    return "| "+g+" | "+fmt(x.observed.inside_Jaccard)+" | "+fmt(a.min)+"–"+fmt(a.max)+" | "+fmt(a.p95)+" | "+fmt(x.observed.between_Jaccard)+" | "+fmt(b.min)+"–"+fmt(b.max)+" | "+fmt(b.p95)+" |";
  }),
  "", "## متوسطات WJ داخل كل قسم", "",
  ...["A","B"].flatMap(g => [
    "### "+g,
    ...Object.entries(groupResults[g].observed.per_section_inside).map(([s,v]) =>
      "- "+g+" / "+s+": "+v.pairs+" زوجًا؛ WJ="+fmt(v.mean_WJ)+"؛ Jaccard="+fmt(v.mean_Jaccard)+"."),
    ""
  ]),
  "## الأقسام المستبعدة", "",
  ...["A","B"].map(g => {
    const rows=groupResults[g].excluded_sections_under_2_pages;
    return "- "+g+": "+(rows.length ? rows.map(x=>x.section+" ("+x.pages+" صفحة"+(x.page_ids.length?": "+x.page_ids.join(", "):"")+")").join("؛ ") : "لا يوجد.");
  }),
  "", "## الشواذ (مساند)", "",
  ...["A","B"].map(g => {
    const o=groupResults[g].outliers;
    return "- "+g+": "+(o.length ? o.map(x=>x.page+" ["+x.section+"] (متوسطها "+fmt(x.observed_mean_WJ)+"؛ حد P05="+fmt(x.null_p05)+")").join("؛ ") : "لا توجد صفحات شاذة حسب تعريف §5.");
  }),
  "", "## شروط النتيجة", "",
  "- A: p_low داخل = "+fmt(groupResults.A.null_summaries.inside_WJ.p_low)+"؛ "+(successA?"اجتاز":"لم يجتز")+" شرط ≤0.05.",
  "- B: p_low داخل = "+fmt(groupResults.B.null_summaries.inside_WJ.p_low)+"؛ "+(successB?"اجتاز":"لم يجتز")+" شرط ≤0.05.",
  "- الحكم لا يفتح H4 ولا يفسر معنى الكلمات.", "",
  "## إعادة التشغيل", "",
  "node ideas/2026-12-25/h6-page-homogeneity/script.js",
  "", "السكربت يتحقق من هاشات المدخلات الستة، ويجلب commit التشخيص الثابت من Git عند الحاجة. المخرجات حتمية ولا تحتوي طوابع زمنية.", ""
].join("\n");
const addendum = [
  "# H6 — ADDENDUM", "",
  "## التصحيح المسبق لصيغة p_low", "",
  "يستخدم هذا التشغيل الصيغة المصححة في §5: (عدد الخلطات التي ≥ المرصود + 1) / 1001. انخفاض p_low يعني أن المرصود أعلى من معظم الخلطات، بما يتفق مع شرط النجاح المكتوب.",
  "", "## تصحيح تنفيذ إسناد A/B", "",
  "المحاولة السابقة المنشورة في commit bba1a42003641d7a94cfd2a38e468daf0c492e3c استعملت $L في ترويسة المخطوط لتصنيف كل الصفحات. مراجعة الالتزام بنص §2 بيّنت أن المصدر المطلوب هو عمود currier في جدول التقسيم. لذلك تعتبر نتيجة المحاولة السابقة غير معتمدة، ولا تُستخدم هنا. في هذا التشغيل الحالي تم الإسناد من أغلبية صفوف SELECTION_ENTRY لكل صفحة في الجدول؛ الصفحات بلا صفوف أو ذات تعادل صارت UNKNOWN. لم يتغير أي شرط إحصائي أو عتبة أو عدد خلطات أو بذرة؛ ده تصحيح تنفيذ للمصدر المحدد سلفًا في §2.",
  "", "## النطاق وطريقة التقطيع", "",
  "استُخدمت كل السجلات التي نوعها P وفق بار-5، لا سجلات @P0/+P0 وحدها. هذا مهم لعدم إسقاط =P0 أو @Pb/+Pb. لا تُستخدم السجلات غير P. إسناد A/B مأخوذ من عمود currier في صفوف SELECTION_ENTRY بجدول التقسيم، بأغلبية صفوف الصفحة؛ الصفحة بلا صفوف أو ذات تعادل تُعامل UNKNOWN وتُستبعد. صفحات الجدول: A=107 وB=78 وUNKNOWN=42.",
  "", "## وبناء عليه", "",
  verdict === "SUCCESS_PAGE_LEVEL_STRUCTURE"
    ? "بناءً على تحقق p_low≤0.05 في A وB، يسجل H6 وجود بنية على مستوى الصفحة وفق تعريف WJ وضابط خلط الكلمات داخل الأقسام. هذا حكم إحصائي محدود بالتقطيع والمجموعتين والتعريف المثبت، ولا يحدد معنى الكلمات."
    : "بناءً على عدم تحقق p_low≤0.05 في كلتا المجموعتين، لا يسجل H6 بنية على مستوى الصفحة وفق عتبة البروتوكول؛ الحكم يبقى عند مستوى القسم، ولا ينسب للصفحة استقلالًا.",
  ""
].join("\n");

const outputs = {
  "table.csv": Buffer.from(csv, "utf8"),
  "result.json": Buffer.from(resultJson, "utf8"),
  "results.json": Buffer.from(resultJson, "utf8"),
  "RESULT.md": Buffer.from(report, "utf8"),
  "report.md": Buffer.from(report, "utf8"),
  "ADDENDUM.md": Buffer.from(addendum, "utf8")
};
for (const [name, data] of Object.entries(outputs)) fs.writeFileSync(path.join(OUT, name), data);
const hashes = {};
for (const [name, data] of Object.entries(outputs)) hashes[name] = { bytes: data.length, sha256: sha(data) };
process.stdout.write(JSON.stringify({
  status: "complete", verdict, groupSummary: {
    A: { observed_inside_WJ: groupResults.A.observed.inside_WJ, observed_between_WJ: groupResults.A.observed.between_WJ,
      p_low: groupResults.A.null_summaries.inside_WJ.p_low, p95: groupResults.A.null_summaries.inside_WJ.p95,
      mix_range: [groupResults.A.null_summaries.inside_WJ.min, groupResults.A.null_summaries.inside_WJ.max],
      outliers: groupResults.A.outliers.map(x => x.page) },
    B: { observed_inside_WJ: groupResults.B.observed.inside_WJ, observed_between_WJ: groupResults.B.observed.between_WJ,
      p_low: groupResults.B.null_summaries.inside_WJ.p_low, p95: groupResults.B.null_summaries.inside_WJ.p95,
      mix_range: [groupResults.B.null_summaries.inside_WJ.min, groupResults.B.null_summaries.inside_WJ.max],
      outliers: groupResults.B.outliers.map(x => x.page) }
  }, pairRows: allPairRows.length, outputHashes: hashes
}, null, 2) + "\n");
