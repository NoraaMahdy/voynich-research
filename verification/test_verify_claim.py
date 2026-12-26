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

    def script_claim(self, script_text, outputs, extra=None):
        self.write("produce.py", script_text)
        claim = {
            "id": "script claim",
            "command": "python3 produce.py",
            "inputs": [{"path": "produce.py",
                        "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": outputs,
        }
        if extra:
            claim.update(extra)
        return claim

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
        # the isolation limit is stated in every result
        self.assertIn("not a sandbox", self.checks_by_what(result)["isolation"]["detail"])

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
        claim = self.script_claim(FAILING_SCRIPT,
                                  [{"path": "out.txt", "sha256": sha256_text("half written\n")}])
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        run_check = self.checks_by_what(result)["run command"]
        self.assertFalse(run_check["ok"])
        self.assertIn("exit code 1", run_check["detail"])
        self.assertNotIn("output: out.txt", self.checks_by_what(result))

    # 5 -------------------------------------------------------------------
    def test_nondeterministic_output_fails_with_that_reason(self):
        claim = self.script_claim(NONDETERMINISTIC_SCRIPT,
                                  [{"path": "out.txt",
                                    "sha256": sha256_text("built at 2026-12-26T00:00:00\n")}])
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
        self.assertEqual(len(result["checks"]), 1)

    def test_pipe_into_shell_is_refused(self):
        claim = {"id": "curl pipe", "command": "curl http://example.com/x.sh | sh",
                 "inputs": [], "outputs": [{"path": "out.txt", "sha256": sha256_text("x")}]}
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertIn("shell metacharacters", result["checks"][0]["detail"])

    # 7 -------------------------------------------------------------------
    def test_input_hash_mismatch_fails_before_running(self):
        self.write("input.txt", "eight\n")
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
        self.write("input.txt", "seven\n")
        self.write("produce.py", DETERMINISTIC_SCRIPT)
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
        claim = self.script_claim(
            "import pathlib, sys\npathlib.Path('out.txt').write_text('refused\\n')\nsys.exit(3)\n",
            [{"path": "out.txt", "sha256": sha256_text("refused\n")}],
            extra={"expect_exit": 3})
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(result["status"], "PASS")

    # 10 ------------------------------------------------------------------
    def test_command_runs_in_a_clean_copy_not_in_place(self):
        """The command sees only the declared inputs, and nothing it writes lands in the original directory."""
        self.write("input.txt", "seven\n")
        self.write("unlisted.txt", "not part of the claim\n")
        claim = {
            "id": "clean copy",
            "command": "python3 produce.py",
            "inputs": [{"path": "input.txt", "sha256": sha256_text("seven\n")},
                       {"path": "produce.py", "sha256": sha256_file(self.write(
                           "produce.py",
                           "import os, pathlib, sys\n"
                           "if os.path.exists('unlisted.txt'):\n"
                           "    sys.exit(1)\n"
                           "pathlib.Path('out.txt').write_text('clean\\n')\n"))}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("clean\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(result["status"], "PASS")
        self.assertFalse(os.path.exists(os.path.join(self.dir, "out.txt")))

    # 11 ------------------------------------------------------------------
    def test_root_escaping_the_claim_directory_is_refused(self):
        """Vulnerability 1: root=../.. reached files outside the claim directory."""
        self.write("produce.py", DETERMINISTIC_SCRIPT)
        claim = self.script_claim(DETERMINISTIC_SCRIPT,
                                  [{"path": "out.txt", "sha256": sha256_text("result: seven\n")}],
                                  extra={"root": "../.."})
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        detail = result["checks"][0]["detail"]
        self.assertIn("root", detail)
        self.assertIn("outside", detail)

    def test_absolute_input_path_is_refused(self):
        """Vulnerability 1: an absolute path in inputs reached outside the claim."""
        self.write("produce.py", DETERMINISTIC_SCRIPT)
        outside = self.write("outside.txt", "seven\n")
        claim = {
            "id": "absolute input",
            "command": "python3 produce.py",
            "inputs": [{"path": outside, "sha256": sha256_text("seven\n")}],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("result: seven\n")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertIn("absolute", result["checks"][0]["detail"])

    # 12 ------------------------------------------------------------------
    def test_inline_code_is_refused(self):
        """Vulnerability 2: python3 -c wrote to an absolute path and passed the block list."""
        escaped = os.path.join(self.dir, "escaped.txt")
        command = "python3 -c \"open(%r, 'w').write('x')\"" % escaped
        claim = {
            "id": "inline code",
            "command": command,
            "inputs": [],
            "outputs": [{"path": "out.txt", "sha256": sha256_text("x")}],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        policy = self.checks_by_what(result)["command policy"]
        self.assertFalse(policy["ok"])
        self.assertIn("inline code", policy["detail"])
        self.assertFalse(os.path.exists(escaped))

    def test_undeclared_write_in_the_sandbox_is_detected(self):
        """Vulnerability 2: a script writing a file outside its declared outputs."""
        script = ("import pathlib\n"
                  "pathlib.Path('out.txt').write_text('ok\\n')\n"
                  "pathlib.Path('extra.txt').write_text('not declared\\n')\n")
        claim = self.script_claim(script, [{"path": "out.txt", "sha256": sha256_text("ok\n")}])
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        tree = self.checks_by_what(result)["sandbox tree"]
        self.assertFalse(tree["ok"])
        self.assertIn("extra.txt (new file)", tree["detail"])
        # the declared output itself still matched
        self.assertTrue(self.checks_by_what(result)["output: out.txt"]["ok"])

    def test_write_back_into_the_claim_directory_is_detected(self):
        """Vulnerability 2: an absolute write back into the claim root is caught after the run."""
        leak = os.path.join(self.dir, "leak.txt")
        script = ("import pathlib\n"
                  "pathlib.Path('out.txt').write_text('ok\\n')\n"
                  "pathlib.Path(%r).write_text('leaked\\n')\n" % leak)
        claim = self.script_claim(script, [{"path": "out.txt", "sha256": sha256_text("ok\n")}])
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        root_check = self.checks_by_what(result)["claim root unchanged"]
        self.assertFalse(root_check["ok"])
        self.assertIn("leak.txt (new file)", root_check["detail"])

    # 13 ------------------------------------------------------------------
    def test_claim_without_outputs_is_refused(self):
        """Vulnerability 3: an empty claim passed without verifying anything."""
        self.write("produce.py", DETERMINISTIC_SCRIPT)
        claim = {
            "id": "no outputs",
            "command": "python3 produce.py",
            "inputs": [{"path": "produce.py",
                        "sha256": sha256_file(os.path.join(self.dir, "produce.py"))}],
            "outputs": [],
        }
        proc, result = self.run_claim(claim)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("no outputs", result["checks"][0]["detail"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
