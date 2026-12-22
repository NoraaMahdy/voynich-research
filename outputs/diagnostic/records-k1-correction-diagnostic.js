#!/usr/bin/env node
// DIAGNOSTIC ONLY — SYS-RECORDS-1 corrected K1 probe.
// Not an official attempt; does not consume MAX_PIPELINE_RUNS.
// No path verdict, A1/A2, Bar_q, DELTA, K2, or K3 is computed.
// Run from repository root:
// node outputs/diagnostic/records-k1-correction-diagnostic.js \
//   inputs/ZL3b-n.txt \
//   plans/2026-12-21/shared/positive-control-record-20261221.csv \
//   > outputs/diagnostic/records-k1-correction-diagnostic-raw.json
// The slot table is written beside this script.

"use strict";
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");

const EXPECTED = {
  manuscript: {
    bytes: 411671,
    sha256: "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
  },
  positiveControl: {
    bytes: 13359,
    sha256: "3441f0c1b1d6ab8f58fd7c1b9a31c4ae64167553d1b1088466a4715ff4e8992c"
  }
};
const EXPECTED_TOTALS = { lines: 3690, words: 32396, units: 146741, pairs: 114345, alphabet: 31 };
const EXPECTED_SPLITS = {
  learn: { lines: 2200, words: 19341, sha256: "417c7dbaff748da0cb51cac85bb6c346771dbb14cc01b2f807fb7dccd583f416" },
  selection: { lines: 943, words: 8273, sha256: "a703a8a0e898066c4229e9391af1201418f30cde11f8715d9357c78351bc1fab" },
  heldout: { lines: 547, words: 4782, sha256: "0ac0864a7dce50ed603ce197b3ec00aa256f8e698fea2249c6f3ac865a3eaba5" }
};
const OLD_V31_COVERAGE = 0.3987274655355249;
const THRESHOLD = 0.80;
const COMPOUNDS = ["cth", "ckh", "cph", "cfh", "ch", "sh"];

function sha256Bytes(buf) { return crypto.createHash("sha256").update(buf).digest("hex"); }
function sha256Text(s) { return sha256Bytes(Buffer.from(s, "utf8")); }
function assert(ok, message) { if (!ok) throw new Error("DIAGNOSTIC_STOP: " + message); }
function readChecked(file, expected, label) {
  const b = fs.readFileSync(file);
  const got = { bytes: b.length, sha256: sha256Bytes(b) };
  assert(got.bytes === expected.bytes, label + " byte count mismatch: " + JSON.stringify(got));
  assert(got.sha256 === expected.sha256, label + " SHA-256 mismatch: " + JSON.stringify(got));
  return { bytes: b.length, text: b.toString("utf8"), sha256: got.sha256 };
}
function su(word) {
  const out = [];
  for (let i = 0; i < word.length;) {
    const g = COMPOUNDS.find(x => word.startsWith(x, i));
    if (g) { out.push(g); i += g.length; }
    else { out.push(word[i]); i += 1; }
  }
  return out;
}
// BPS-1 cleaning functions reproduced from bps1-package.json.
function cleanWords(raw) {
  let b = raw.replace(/\[([^:\]]*):[^\]]*\]/g, "$1");
  b = b.replace(/\{[^}]*\}/g, "").replace(/<[^>]*>/g, "");
  b = b.replace(/@\d+;?/g, "").replace(/\d+/g, "");
  b = b.replace(/[.,\-]/g, " ");
  b = b.replace(/[!?;:'"()\[\]{}%$&*+=_\/\\|~^#]/g, "");
  return b.trim().split(/\s+/).filter(Boolean);
}
function parseManuscript(text) {
  const pageSection = new Map(), rows = [];
  for (const line of text.split(/\r?\n/)) {
    let m = line.match(/^<([^,>]+)>\s*<!\s*(.*?)>/);
    if (m && m[2].includes("$I=")) {
      const sm = m[2].match(/\$I=(\S+)/);
      if (sm) pageSection.set(m[1], sm[1]);
      continue;
    }
    m = line.match(/^<([^,>]+),([^>]+)>\s*(.*)/);
    if (!m) continue;
    const [, locus, typ, raw] = m;
    if (typ !== "@P0" && typ !== "+P0") continue;
    const words = cleanWords(raw);
    if (words.length >= 4) rows.push({ locus, section: pageSection.get(locus.split(".")[0]) || "?", typ, words });
  }
  return rows;
}
function totalsFor(rows) {
  const counts = new Map();
  const totals = { lines: rows.length, words: 0, units: 0, pairs: 0, alphabet: 0 };
  for (const row of rows) for (const word of row.words) {
    totals.words++;
    const units = su(word);
    totals.units += units.length;
    totals.pairs += Math.max(0, units.length - 1);
    for (const u of units) counts.set(u, (counts.get(u) || 0) + 1);
  }
  totals.alphabet = counts.size;
  return totals;
}
function reservedCount(n) { return Math.floor((3 * n + 10) / 20); }
function learnCount(n) { return Math.floor((7 * n + 5) / 10); }
function membershipHash(loci) { return sha256Text(loci.slice().sort().join("\n") + "\n"); }
function splitManuscript(rows) {
  const bySection = new Map();
  for (const row of rows) {
    if (!bySection.has(row.section)) bySection.set(row.section, []);
    bySection.get(row.section).push(row);
  }
  const parts = { learn: [], selection: [], heldout: [] };
  for (const section of [...bySection.keys()].sort()) {
    const ordered = bySection.get(section).slice().sort((a, b) => {
      const ah = sha256Text(a.locus + "42"), bh = sha256Text(b.locus + "42");
      return ah < bh ? -1 : ah > bh ? 1 : a.locus < b.locus ? -1 : a.locus > b.locus ? 1 : 0;
    });
    const words = ordered.reduce((n, row) => n + row.words.length, 0);
    const nReserved = words < 200 ? 0 : reservedCount(ordered.length);
    const held = ordered.slice(0, nReserved), rest = ordered.slice(nReserved);
    const nLearn = learnCount(rest.length);
    parts.heldout.push(...held);
    parts.learn.push(...rest.slice(0, nLearn));
    parts.selection.push(...rest.slice(nLearn));
  }
  const counts = Object.fromEntries(Object.entries(parts).map(([k, v]) => [
    k, { lines: v.length, words: v.reduce((n, row) => n + row.words.length, 0) }
  ]));
  const hashes = Object.fromEntries(Object.entries(parts).map(([k, v]) => [k, membershipHash(v.map(r => r.locus))]));
  for (const k of Object.keys(EXPECTED_SPLITS)) {
    assert(counts[k].lines === EXPECTED_SPLITS[k].lines, k + " line count mismatch");
    assert(counts[k].words === EXPECTED_SPLITS[k].words, k + " word count mismatch");
    assert(hashes[k] === EXPECTED_SPLITS[k].sha256, k + " membership hash mismatch");
  }
  return { parts, counts, hashes };
}
function splitEntries(entries) {
  const order = entries.map((_, i) => i).sort((a, b) => {
    const ah = sha256Text(String(a) + "42"), bh = sha256Text(String(b) + "42");
    return ah < bh ? -1 : ah > bh ? 1 : a - b;
  });
  const held = order.slice(0, reservedCount(entries.length));
  const rest = order.slice(held.length), nLearn = learnCount(rest.length);
  return {
    learn: rest.slice(0, nLearn).map(i => entries[i]),
    selection: rest.slice(nLearn).map(i => entries[i]),
    heldout: held.map(i => entries[i])
  };
}
function extractTemplate(learn) {
  const lengthCounts = new Map();
  for (const row of learn) lengthCounts.set(row.length, (lengthCounts.get(row.length) || 0) + 1);
  const maxFrequency = Math.max(...lengthCounts.values());
  const L = Math.min(...[...lengthCounts].filter(([, n]) => n === maxFrequency).map(([length]) => length));
  const sameLength = learn.filter(row => row.length === L);
  const slots = [];
  for (let p = 0; p < L; p++) {
    const counts = new Map();
    for (const row of sameLength) {
      const value = row[p].toLowerCase();
      counts.set(value, (counts.get(value) || 0) + 1);
    }
    const ordered = [...counts].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0));
    const inventory80 = [];
    let accumulated = 0;
    for (const [value, n] of ordered) {
      inventory80.push(value);
      accumulated += n;
      if (accumulated >= 0.8 * sameLength.length) break;
    }
    slots.push({
      slot: p + 1, n: sameLength.length, distinct: counts.size,
      inventory80, inventory80_size: inventory80.length,
      inventory80_share: accumulated / sameLength.length,
      type: inventory80.length <= 30 ? "closed" : "open"
    });
  }
  return { L_star: L, n_learn_L: sameLength.length, slots, degenerate: !slots.some(s => s.type === "closed") };
}
// Corrected proposal: all selection entries; cell-level N; D=sum(max(L*, row length)).
function correctedK1(learn, evaluation) {
  const template = extractTemplate(learn), L = template.L_star;
  const sets = template.slots.map(s => new Set(s.inventory80));
  const slotMatches = Array(L).fill(0), slotObserved = Array(L).fill(0);
  let numerator = 0, denominator = 0, extraWords = 0, shortEntries = 0, longEntries = 0;
  for (const row of evaluation) {
    denominator += Math.max(L, row.length);
    if (row.length < L) shortEntries++;
    if (row.length > L) { longEntries++; extraWords += row.length - L; }
    for (let p = 0; p < Math.min(L, row.length); p++) {
      slotObserved[p]++;
      if (sets[p].has(row[p].toLowerCase())) { slotMatches[p]++; numerator++; }
    }
  }
  return {
    template, numerator, denominator,
    coverage: denominator === 0 ? null : numerator / denominator,
    zero_denominator: denominator === 0,
    eval_count: evaluation.length, slotMatches, slotObserved,
    extra_words_after_Lstar: extraWords, short_entries: shortEntries, long_entries: longEntries
  };
}
function compactMetric(m) {
  return {
    L_star: m.template.L_star, n_learn_L: m.template.n_learn_L,
    learn_entries: m._learn_entries, eval_entries: m.eval_count,
    slots: m.template.slots.map(s => ({
      slot: s.slot, n: s.n, distinct: s.distinct,
      inventory80_size: s.inventory80_size, inventory80_share: s.inventory80_share, type: s.type
    })),
    numerator_N: m.numerator, denominator_D: m.denominator,
    coverage: m.coverage, zero_denominator: m.zero_denominator,
    slot_matches: m.slotMatches, slot_observed: m.slotObserved,
    short_entries: m.short_entries, long_entries: m.long_entries,
    extra_words_after_Lstar: m.extra_words_after_Lstar
  };
}
function toCsv(rows) {
  const headers = ["record_scope","row_type","dataset","slot","L_star","n_learn_L","learn_entries","eval_entries","inventory80_size","inventory80_share","observed_cells","matching_cells","numerator_N","denominator_D","coverage","old_v3_1_coverage","difference_new_minus_old"];
  const esc = x => {
    const s = x === null || x === undefined ? "" : String(x);
    return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  };
  return [headers.join(","), ...rows.map(r => headers.map(h => esc(h === "record_scope" ? "DIAGNOSTIC_ONLY_NOT_OFFICIAL_ATTEMPT" : r[h])).join(","))].join("\n") + "\n";
}

const manuscriptPath = process.argv[2] || "inputs/ZL3b-n.txt";
const positivePath = process.argv[3] || "plans/2026-12-21/shared/positive-control-record-20261221.csv";
const tablePath = process.argv[4] || path.join(__dirname, "records-k1-correction-diagnostic-table.csv");
const ms = readChecked(manuscriptPath, EXPECTED.manuscript, "ZL3b-n.txt");
const pc = readChecked(positivePath, EXPECTED.positiveControl, "positive-control-record-20261221.csv");
const rows = parseManuscript(ms.text);
const totals = totalsFor(rows);
for (const k of Object.keys(EXPECTED_TOTALS)) assert(totals[k] === EXPECTED_TOTALS[k], "reference total mismatch: " + k);
const split = splitManuscript(rows);
const pcEntries = pc.text.trimEnd().split(/\r?\n/).slice(1).map(line => line.split(",").map(x => x.toLowerCase()));
assert(pcEntries.length === 400 && pcEntries.every(row => row.length === 6), "positive-control shape mismatch");
const pcSplit = splitEntries(pcEntries);
const manuscriptLearn = split.parts.learn.map(r => r.words);
const manuscriptSelection = split.parts.selection.map(r => r.words);
const k1a = correctedK1(pcSplit.learn, pcSplit.selection);
const k1b = correctedK1(manuscriptLearn, manuscriptSelection);
k1a._learn_entries = pcSplit.learn.length;
k1b._learn_entries = manuscriptLearn.length;
const difference = k1b.coverage - OLD_V31_COVERAGE;
const raw = {
  diagnostic: true,
  official_attempt: false,
  consumes_MAX_PIPELINE_RUNS: false,
  diagnostic_scope: "K1a and K1b cell-coverage calculation only; no path verdict or dependent metrics",
  source_commit: "9cb840da1b13698b15d649271d69b4a5f2ab5147",
  input_checks: {
    "ZL3b-n.txt": { bytes: ms.bytes, sha256: ms.sha256 },
    "positive-control-record-20261221.csv": { bytes: pc.bytes, sha256: pc.sha256 }
  },
  manuscript_totals: totals,
  manuscript_split_counts: split.counts,
  manuscript_split_membership_sha256: split.hashes,
  K1a: compactMetric(k1a),
  K1b: compactMetric(k1b),
  comparison_to_v3_1: {
    old_coverage: OLD_V31_COVERAGE,
    corrected_coverage: k1b.coverage,
    difference_new_minus_old: difference,
    absolute_difference_magnitude: Math.abs(difference),
    percentage_point_difference: difference * 100
  },
  threshold: THRESHOLD,
  comparison_operator: "strictly greater than"
};
const tableRows = [];
for (const [dataset, metric] of [["K1a_positive_control", k1a], ["K1b_manuscript", k1b]]) {
  const old = dataset === "K1b_manuscript" ? OLD_V31_COVERAGE : "";
  const diff = dataset === "K1b_manuscript" ? difference : "";
  tableRows.push({
    row_type: "summary", dataset, L_star: metric.template.L_star,
    n_learn_L: metric.template.n_learn_L, learn_entries: metric._learn_entries,
    eval_entries: metric.eval_count, numerator_N: metric.numerator,
    denominator_D: metric.denominator, coverage: metric.coverage,
    old_v3_1_coverage: old, difference_new_minus_old: diff
  });
  metric.template.slots.forEach((s, i) => tableRows.push({
    row_type: "slot", dataset, slot: s.slot, L_star: metric.template.L_star,
    n_learn_L: metric.template.n_learn_L, learn_entries: metric._learn_entries,
    eval_entries: metric.eval_count, inventory80_size: s.inventory80_size,
    inventory80_share: s.inventory80_share, observed_cells: metric.slotObserved[i],
    matching_cells: metric.slotMatches[i], numerator_N: metric.slotMatches[i],
    denominator_D: metric.eval_count, coverage: metric.slotMatches[i] / metric.eval_count
  }));
  if (metric.extra_words_after_Lstar > 0) tableRows.push({
    row_type: "extra_words", dataset, slot: "EXTRA_AFTER_LSTAR",
    L_star: metric.template.L_star, n_learn_L: metric.template.n_learn_L,
    learn_entries: metric._learn_entries, eval_entries: metric.eval_count,
    observed_cells: metric.extra_words_after_Lstar, matching_cells: 0,
    numerator_N: 0, denominator_D: metric.extra_words_after_Lstar, coverage: 0
  });
}
fs.writeFileSync(tablePath, toCsv(tableRows), "utf8");
process.stdout.write(JSON.stringify(raw, null, 2) + "\n");
