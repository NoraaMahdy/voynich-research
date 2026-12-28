#!/usr/bin/env python3
# AUTHOR: Instinct
"""Tests for GPT's independent T1 check (gpt_t1_check.py).

Run from anywhere:

    python3 -m unittest discover -s tests -v
    python3 tests/test_gpt_t1_check.py

What this proves:
  * the two inputs the check reads are present with the hashes the protocol and
    gpt-t1-check-results.md record (the Number Gate's input-hash leg);
  * the check runs from a clean checkout with no arguments and no network;
  * two runs produce byte-identical output (determinism);
  * the headline numbers are the ones recorded in gpt-t1-check-results.md, so
    the document and the script cannot drift apart silently.
"""
import hashlib
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "outputs" / "2026-12-25" / "herbal-name-slot" / "gpt_t1_check.py"
RESULTS_DOC = ROOT / "outputs" / "2026-12-25" / "herbal-name-slot" / "gpt-t1-check-results.md"

ZL3B = ROOT / "inputs" / "ZL3b-n.txt"
SECTION_MAP = ROOT / "inputs" / "section-map-pages.csv"

EXPECTED_INPUT_SHA256 = {
    ZL3B: "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    SECTION_MAP: "937b22e8e51334b6e9b95be6c4b9324cdc7b166859eb409ccb0fcb106d85833d",
}

EXPECTED_LINES = [
    "  T1_herbal = 0.0242 on 124 eligible herbal pages",
    "  T1_recipes = 0.0800 on 25 eligible recipes pages",
    "  template established (T1 >= 0.40): no",
    "  name slot: T1",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_check():
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


class TestGptT1Check(unittest.TestCase):
    def test_inputs_present_with_recorded_hashes(self):
        for path, expected in EXPECTED_INPUT_SHA256.items():
            self.assertTrue(path.is_file(), "missing input: %s" % path)
            self.assertEqual(sha256(path), expected, "input hash changed: %s" % path)

    def test_runs_and_exits_zero(self):
        proc = run_check()
        self.assertEqual(
            proc.returncode, 0,
            "gpt_t1_check.py failed:\n%s" % proc.stderr.decode("utf-8", "replace"),
        )
        self.assertIn(b"headline", proc.stdout)

    def test_two_runs_are_byte_identical(self):
        first, second = run_check(), run_check()
        self.assertEqual(first.returncode, 0)
        self.assertEqual(second.returncode, 0)
        self.assertEqual(first.stdout, second.stdout, "output is not deterministic")

    def test_headline_numbers_match_the_recorded_results(self):
        out = run_check().stdout.decode("utf-8")
        for line in EXPECTED_LINES:
            self.assertIn(line, out, "recorded line missing from output: %r" % line)

    def test_script_hash_matches_the_results_document(self):
        if not RESULTS_DOC.is_file():
            self.skipTest("results document not present")
        text = RESULTS_DOC.read_text(encoding="utf-8")
        recorded = None
        for line in text.splitlines():
            if "Script md5:" in line:
                recorded = line.split("Script md5:")[1].strip().strip("`").strip()
                break
        self.assertIsNotNone(recorded, "no 'Script md5:' line in the results document")
        actual = hashlib.md5(SCRIPT.read_bytes()).hexdigest()
        self.assertEqual(actual, recorded,
                         "script changed since the results document was written")


if __name__ == "__main__":
    unittest.main(verbosity=2)
