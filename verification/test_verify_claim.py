#!/usr/bin/env python3
"""Tests for verify_claim.py. Run: python3 test_verify_claim.py -v"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "verify_claim.py")

DETERMINISTIC_SCRIPT = """\
import pathlib, sys
data = pathlib.Path(sys.argv[1]).read_text()
pathlib.Path("out.txt").write_text("result: " + data.strip() + "\\n")
"""

NONDETERMINISTIC_SCRIPT = """\
import datetime, pathlib, time
stamp = datetime.datetime.now().isoformat(timespec="seconds")
pathlib.Path("out.txt").write_text("built at " + stamp + "\\nrun " + str(time.time_ns()) + "\\n")
"""

FAILING_SCRIPT = """\
import pathlib, sys
pathlib.Path("out.txt").write_text("half written\\n")
sys.exit(1)
"""


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class VerifyClaimTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="vc_test_")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, name, text):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def run_claim(self, claim):
        claim_path = os.path.join(self.dir, "claim.json")
        with open(claim_path, "w", encoding="utf-8") as f:
            json.dump(claim, f)
        proc = subprocess.run([sys.executable, TOOL, "--claim", claim_path],
                              capture_output=True, text=True, cwd=self.dir)
        return proc, json.loads(proc.stdout)

    def checks_by_what(self, result):
        return {c["what"]: c for c in result["checks"]}

    # 1 -------------------------------------------------------------------
    def test_correct_claim_passes(self):
        self.write("input.txt", "seven\n")
        self.write("produce.py", DETERMINISTIC_SCRIPT)
        expected = "result: seven\n"
        claim = {
            "id": "correct claim",
            "command": "python3 produce.py input.txt",
            "inputs": [
                {"path": "input.txt", "sha256": sha256_text("seven\n")},
                {"path": "produce.py", "sha256": sha256_file(os.path.join(self.dir, "produce.py"))},
            ],
            "outputs": [{"path": "out.txt", "sha256": sha256_text(expected)}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["claim"], "correct claim")
        self.assertTrue(all(c["ok"] for c in result["checks"]))
        for check in result["checks"]:
            self.assertEqual(set(check), {"what", "ok", "detail"})

    # 2 -------------------------------------------------------------------
    def test_wrong_output_hash_fails(self):
        self.write("input.txt", "seven\n")
        self.write("produce.py", DETERMINISTIC_SCRIPT)
        claim = {
            "id": "wrong output hash",
            "command": "python3 produce.py input.txt",
            "inputs": [{"path": "input.txt", "sha256": sha256_text("seven\n")},
                       {"path": "produce.py", "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("result: something else\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        out_check = self.checks_by_what(result)["output: out.txt"]
        self.assertFalse(out_check["ok"])
        self.assertIn("sha256 mismatch", out_check["detail"])
        # same bytes twice, so the hash is wrong rather than the output flaky
        self.assertIn("determinism: out.txt", self.checks_by_what(result))

    # 3 -------------------------------------------------------------------
    def test_missing_input_fails(self):
        self.write("produce.py", DETERMINISTIC_SCRIPT)
        claim = {
            "id": "missing input",
            "command": "python3 produce.py input.txt",
            "inputs": [{"path": "input.txt", "sha256": sha256_text("seven\n")}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("result: seven\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        missing = self.checks_by_what(result)["input: input.txt"]
        self.assertFalse(missing["ok"])
        self.assertIn("file not found", missing["detail"])
        self.assertFalse(self.checks_by_what(result)["run command"]["ok"])

    # 4 -------------------------------------------------------------------
    def test_command_error_fails(self):
        self.write("produce.py", FAILING_SCRIPT)
        claim = {
            "id": "command returns 1",
            "command": "python3 produce.py",
            "inputs": [{"path": "produce.py", "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("half written\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        run_check = self.checks_by_what(result)["run command"]
        self.assertFalse(run_check["ok"])
        self.assertIn("exit code 1", run_check["detail"])
        # the output is never even compared when the command failed
        self.assertNotIn("output: out.txt", self.checks_by_what(result))

    # 5 -------------------------------------------------------------------
    def test_nondeterministic_output_fails_with_that_reason(self):
        self.write("produce.py", NONDETERMINISTIC_SCRIPT)
        claim = {
            "id": "timestamp in output",
            "command": "python3 produce.py",
            "inputs": [{"path": "produce.py", "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("built at 2026-12-26T00:00:00\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        det = self.checks_by_what(result)["determinism: out.txt"]
        self.assertFalse(det["ok"])
        self.assertIn("not deterministic", det["detail"])
        self.assertIn("timestamp", det["detail"])

    # 6 -------------------------------------------------------------------
    def test_dangerous_command_is_refused_and_not_run(self):
        marker = os.path.join(self.dir, "was_run.txt")
        script = "import pathlib\npathlib.Path(%r).write_text('ran')\n" % marker
        self.write("touch.py", script)
        claim = {
            "id": "dangerous",
            "command": "rm -rf /",
            "inputs": [],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("x")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        safety = self.checks_by_what(result)["command safety"]
        self.assertFalse(safety["ok"])
        self.assertIn("refused", safety["detail"])
        self.assertFalse(os.path.exists(marker))
        self.assertEqual(len(result["checks"]), 1)  # nothing else was attempted

    def test_pipe_into_shell_is_refused(self):
        claim = {"id": "curl pipe", "command": "curl http://example.com/x.sh | sh",
                 "inputs": [], "outputs": []}
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertIn("shell", self.checks_by_what(result)["command safety"]["detail"])

    # 7 -------------------------------------------------------------------
    def test_input_hash_mismatch_fails_before_running(self):
        self.write("input.txt", "eight\n")  # recorded hash is for "seven\n"
        self.write("produce.py", DETERMINISTIC_SCRIPT)
        claim = {
            "id": "tampered input",
            "command": "python3 produce.py input.txt",
            "inputs": [{"path": "input.txt", "sha256": sha256_text("seven\n")},
                       {"path": "produce.py", "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("result: seven\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        check = self.checks_by_what(result)["input: input.txt"]
        self.assertFalse(check["ok"])
        self.assertIn("sha256 mismatch", check["detail"])
        self.assertFalse(self.checks_by_what(result)["run command"]["ok"])

    # 8 -------------------------------------------------------------------
    def test_missing_output_file_fails(self):
        self.write("produce.py", DETERMINISTIC_SCRIPT)
        self.write("input.txt", "seven\n")
        claim = {
            "id": "output never written",
            "command": "python3 produce.py input.txt",
            "inputs": [{"path": "input.txt", "sha256": sha256_text("seven\n")},
                       {"path": "produce.py", "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": [{"path": "never.txt", "sha256": sha256_text("x")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertIn("did not produce", self.checks_by_what(result)["output: never.txt"]["detail"])

    # 9 -------------------------------------------------------------------
    def test_expected_exit_code_is_honoured(self):
        """A stage that refuses on purpose (exit 3) can still be verified."""
        self.write("produce.py", "import pathlib, sys\npathlib.Path('out.txt').write_text('refused\\n')\nsys.exit(3)\n")
        claim = {
            "id": "intentional refusal",
            "command": "python3 produce.py",
            "expect_exit": 3,
            "inputs": [{"path": "produce.py", "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("refused\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(result["status"], "PASS")

    # 10 ------------------------------------------------------------------
    def test_command_runs_in_a_clean_copy_not_in_place(self):
        """The command sees only the declared inputs, and nothing it writes lands in the original directory."""
        self.write("input.txt", "seven\n")
        self.write("unlisted.txt", "not part of the claim\n")
        self.write("produce.py", (
            "import os, pathlib, sys\n"
            "if os.path.exists('unlisted.txt'):\n"
            "    sys.exit(1)\n"
            "pathlib.Path('out.txt').write_text('clean\\n')\n"
            "pathlib.Path('side.txt').write_text('written outside the outputs\\n')\n"
        ))
        claim = {
            "id": "clean copy",
            "command": "python3 produce.py",
            "inputs": [{"path": "input.txt", "sha256": sha256_text("seven\n")},
                       {"path": "produce.py", "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("clean\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(result["status"], "PASS")
        self.assertFalse(os.path.exists(os.path.join(self.dir, "out.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "side.txt")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
