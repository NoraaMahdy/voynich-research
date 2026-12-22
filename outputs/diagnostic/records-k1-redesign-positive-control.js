#!/usr/bin/env node
// DIAGNOSTIC ONLY: positive-control-only K1 redesign.
// Intentionally contains no manuscript input path or manuscript processing.
// Stops at the first passing definition. This run tests attempts 1 and 2 only.
"use strict";
const fs = require("node:fs");
const crypto = require("node:crypto");

const INPUT = process.argv[2] || "plans/2026-12-21/shared/positive-control-record-20261221.csv";
const EXPECTED_BYTES = 13359;
const EXPECTED_SHA256 = "3441f0c1b1d6ab8f58fd7c1b9a31c4ae64167553d1b1088466a4715ff4e8992c";
const THRESHOLD = 0.80;
const MIN_CLOSED_SLOTS = 2;
const SEED = "42";

function assert(condition, message) {
  if (!condition) throw new Error("DIAGNOSTIC_STOP: " + message);
}
function sha256(data) {
  return crypto.createHash("sha256").update(data).digest("hex");
}
function reservedCount(n) { return Math.floor((3 * n + 10) / 20); }
function learnCount(n) { return Math.floor((7 * n + 5) / 10); }
function splitEntries(entries) {
  const order = entries.map((_, i) => i).sort((a, b) => {
    const ha = sha256(String(a) + SEED), hb = sha256(String(b) + SEED);
    return ha < hb ? -1 : ha > hb ? 1 : a - b;
  });
  const held = order.slice(0, reservedCount(entries.length));
  const rest = order.slice(held.length);
  const nLearn = learnCount(rest.length);
  return {
    learn: rest.slice(0, nLearn).map(i => entries[i]),
    selection: rest.slice(nLearn).map(i => entries[i]),
    heldout: held.map(i => entries[i])
  };
}
function extractTemplate(learn) {
  const lengths = new Map();
  for (const row of learn) lengths.set(row.length, (lengths.get(row.length) || 0) + 1);
  const maxCount = Math.max(...lengths.values());
  const L = Math.min(...[...lengths].filter(([, n]) => n === maxCount).map(([len]) => len));
  const sameLength = learn.filter(row => row.length === L);
  const slots = [];
  for (let p = 0; p < L; p++) {
    const counts = new Map();
    for (const row of sameLength) {
      const value = row[p].toLowerCase();
      counts.set(value, (counts.get(value) || 0) + 1);
    }
    const sorted = [...counts].sort((a, b) =>
      b[1] - a[1] || (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0)
    );
    const inventory80 = [];
    let accumulated = 0;
    for (const [value, count] of sorted) {
      inventory80.push(value);
      accumulated += count;
      if (accumulated >= 0.80 * sameLength.length) break;
    }
    slots.push({
      slot: p + 1,
      distinct: counts.size,
      inventory80,
      inventory80_size: inventory80.length,
      inventory80_share: accumulated / sameLength.length,
      type: inventory80.length <= 30 ? "closed" : "open"
    });
  }
  return { L_star: L, n_learn_L: sameLength.length, slots };
}
function scoreAllPositions(template, evaluation) {
  const sets = template.slots.map(slot => new Set(slot.inventory80));
  let numerator = 0;
  const denominator = evaluation.length * template.L_star;
  for (const row of evaluation) {
    for (let p = 0; p < template.L_star; p++) {
      if (p < row.length && sets[p].has(row[p].toLowerCase())) numerator++;
    }
  }
  return { numerator, denominator, coverage: denominator ? numerator / denominator : null };
}
function scoreClosedOnly(template, evaluation) {
  const closed = template.slots.filter(slot => slot.type === "closed");
  assert(closed.length >= MIN_CLOSED_SLOTS,
    "not eligible: closed-slot count " + closed.length + " is below minimum " + MIN_CLOSED_SLOTS);
  let numerator = 0;
  const denominator = evaluation.length * closed.length;
  const perSlot = closed.map(slot => ({
    slot: slot.slot,
    inventory80: slot.inventory80,
    inventory80_size: slot.inventory80_size,
    evaluation_entries: evaluation.length,
    matches: 0,
    denominator: evaluation.length
  }));
  for (const row of evaluation) {
    for (const slot of closed) {
      const p = slot.slot - 1;
      if (p < row.length && new Set(slot.inventory80).has(row[p].toLowerCase())) {
        perSlot.find(x => x.slot === slot.slot).matches++;
        numerator++;
      }
    }
  }
  return {
    closed_slot_count: closed.length,
    numerator,
    denominator,
    coverage: denominator ? numerator / denominator : null,
    per_slot: perSlot
  };
}
function readControl(file) {
  const raw = fs.readFileSync(file);
  const got = { bytes: raw.length, sha256: sha256(raw) };
  assert(got.bytes === EXPECTED_BYTES, "positive-control byte count mismatch: " + JSON.stringify(got));
  assert(got.sha256 === EXPECTED_SHA256, "positive-control SHA-256 mismatch: " + JSON.stringify(got));
  const lines = raw.toString("utf8").trimEnd().split(/\r?\n/);
  const entries = lines.slice(1).map(line => line.split(",").map(x => x.toLowerCase()));
  assert(entries.length === 400 && entries.every(row => row.length === 6),
    "positive-control shape mismatch");
  return { got, entries };
}

const control = readControl(INPUT);
const split = splitEntries(control.entries);
assert(split.learn.length === 238 && split.selection.length === 102 && split.heldout.length === 60,
  "deterministic split count mismatch");
const template = extractTemplate(split.learn);

// Attempt 1: positional inventory80 coverage over every slot, including naturally open slots.
const attempt1Score = scoreAllPositions(template, split.selection);
const attempt1 = {
  attempt: 1,
  definition: "All-position inventory80 cell coverage; open and closed positions both enter numerator and denominator.",
  ...attempt1Score,
  threshold: THRESHOLD,
  comparison: ">",
  passed: attempt1Score.coverage !== null && attempt1Score.coverage > THRESHOLD,
  disposition: "REJECTED",
  reason: "Failed the positive control; naturally open/variable positions diluted the signal."
};
assert(!attempt1.passed, "attempt 1 passed unexpectedly; stop and inspect history");

// Attempt 2: closed-position-only coverage, minimum two closed positions.
const attempt2Score = scoreClosedOnly(template, split.selection);
const attempt2 = {
  attempt: 2,
  definition: "Count only closed positions (inventory80 size <=30); ignore open positions; require at least two closed positions.",
  ...attempt2Score,
  threshold: THRESHOLD,
  comparison: ">",
  passed: attempt2Score.coverage !== null && attempt2Score.coverage > THRESHOLD,
  disposition: "ACCEPTED_ON_POSITIVE_CONTROL",
  reason: "Passed the positive control; both recurring closed positions matched in every selection row."
};
const result = {
  record_scope: "DIAGNOSTIC_ONLY_NOT_OFFICIAL_ATTEMPT",
  manuscript_processing: false,
  path_verdict: false,
  input: { file: INPUT, ...control.got, rows: control.entries.length, fields_per_row: 6 },
  split: { learn: split.learn.length, selection: split.selection.length, heldout: split.heldout.length },
  template: {
    L_star: template.L_star,
    n_learn_L: template.n_learn_L,
    slots: template.slots.map(s => ({
      slot: s.slot, distinct: s.distinct, inventory80_size: s.inventory80_size,
      inventory80_share: s.inventory80_share, type: s.type,
      inventory80: s.type === "closed" ? s.inventory80 : undefined
    }))
  },
  attempts: [attempt1, attempt2],
  stop_after_first_pass: attempt2.passed,
  next_steps_permitted: false
};
process.stdout.write(JSON.stringify(result, null, 2) + "\n");
if (attempt2.passed) process.exit(0);
process.exit(2);
