#!/usr/bin/env python3
"""verify_claim.py — check that a claim's output files really come from its command.

A claim is a JSON file: an id, one command, the input files with their sha256,
and the output files with their sha256. The tool checks the inputs, copies them
into a fresh temporary directory, runs the command there, and compares the
sha256 of every output.

    python3 verify_claim.py --claim claim.json

Prints one JSON result. Exit code 0 = PASS, 3 = FAIL.

Claim format (paths are relative to the claim file's directory unless "root"
says otherwise; "expect_exit" and "timeout" are optional):

    {
      "id": "name of the claim",
      "command": "python3 pkg/pipeline.py compare",
      "workdir": ".",                      optional, cwd for the command
      "expect_exit": 0,                    optional, default 0
      "timeout": 120,                      optional, seconds
      "inputs":  [{"path": "pkg/pipeline.py", "sha256": "..."}],
      "outputs": [{"path": "pkg/out/refusal.json", "sha256": "..."}]
    }
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

EXIT_PASS = 0
EXIT_FAIL = 3
DEFAULT_TIMEOUT = 120

# Commands refused before anything runs. Each entry is (pattern, reason).
# The list is deliberately short and readable: it blocks the classic ways a
# claim could damage the machine or its data, not every dangerous program.
BLOCKED_PATTERNS = [
    (re.compile(r"\brm\s+(-[A-Za-z]*[rR][A-Za-z]*|-[A-Za-z]*[fF][A-Za-z]*)"),
     "recursive or forced delete (rm -r / rm -f)"),
    (re.compile(r">\s*/dev/(sd|hd|nvme|disk|vd)"),
     "writing straight to a raw disk device"),
    (re.compile(r"\bdd\b[^|;&]*\bof=/dev/"),
     "raw device write (dd of=/dev/...)"),
    (re.compile(r"\bmkfs(\.[a-z0-9]+)?(\s|$)"),
     "formatting a filesystem (mkfs)"),
    (re.compile(r"\b(shutdown|reboot|halt|poweroff)\b"),
     "shutting the machine down"),
    (re.compile(r":\s*\(\s*\)\s*\{"),
     "fork bomb"),
    (re.compile(r"\bsudo\b"),
     "privilege escalation (sudo)"),
    (re.compile(r"\bch(mod|own)\s+-R\s+[^ ]+\s+/(\s|$)"),
     "recursive chmod/chown from the root"),
    (re.compile(r">\s*/(etc|boot|sys|proc|usr|bin|sbin|lib)/"),
     "writing into a system directory"),
    (re.compile(r"\b(curl|wget)\b[^|;&]*\|\s*(ba|z|k|da)?sh\b"),
     "piping a download into a shell"),
    (re.compile(r"\bkill\s+(-9\s+)?-1\b"),
     "killing every process"),
]

TIMESTAMP_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2})?"          # 2026-12-26T16:33:01
    r"|\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun) [A-Z][a-z]{2} +\d{1,2} \d{2}:\d{2}:\d{2} \d{4}\b"  # ctime
    r"|\b1[6-9]\d{8}\b"                                    # unix epoch seconds
)


class ClaimError(Exception):
    """A claim that cannot be run at all (bad shape, unsafe path, unsafe command)."""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def safe_relpath(path, what):
    """A relative path that stays inside the sandbox. Absolute paths and '..' are refused."""
    if not isinstance(path, str) or not path.strip():
        raise ClaimError("%s: path must be a non-empty string" % what)
    p = path.strip().replace("\\", "/")
    if os.path.isabs(p) or re.match(r"^[A-Za-z]:", p):
        raise ClaimError("%s: '%s' is absolute; use a path relative to the claim's root" % (what, path))
    norm = os.path.normpath(p)
    if norm == "." or norm.startswith("../") or norm == "..":
        raise ClaimError("%s: '%s' points outside the claim's root" % (what, path))
    return norm


def workdir_rel(claim):
    """The command's cwd, relative to the claim's root. '.' means the root itself."""
    wd = claim.get("workdir")
    if wd is None or str(wd).strip() in ("", "."):
        return "."
    return safe_relpath(wd, "workdir")


def check_claim_shape(claim):
    if not isinstance(claim, dict):
        raise ClaimError("claim must be a JSON object")
    if not isinstance(claim.get("command"), str) or not claim["command"].strip():
        raise ClaimError("claim needs a non-empty 'command' string")
    for key in ("inputs", "outputs"):
        value = claim.get(key)
        if value is None:
            raise ClaimError("claim needs '%s' (a list, possibly empty)" % key)
        if not isinstance(value, list):
            raise ClaimError("'%s' must be a list" % key)
        for i, item in enumerate(value):
            if not isinstance(item, dict):
                raise ClaimError("%s[%d] must be an object" % (key, i))
            safe_relpath(item.get("path"), "%s[%d].path" % (key, i))
            digest = item.get("sha256")
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest.strip()):
                raise ClaimError("%s[%d].sha256 must be a 64-character hex digest" % (key, i))
    expect_exit = claim.get("expect_exit", 0)
    if not isinstance(expect_exit, int):
        raise ClaimError("'expect_exit' must be an integer")
    timeout = claim.get("timeout", DEFAULT_TIMEOUT)
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ClaimError("'timeout' must be a positive number of seconds")
    workdir_rel(claim)


def blocked_reason(command):
    for pattern, reason in BLOCKED_PATTERNS:
        if pattern.search(command):
            return reason
    return None


def check_inputs(inputs, base_dir):
    """Return (checks, ok). Every input must exist and match its recorded sha256."""
    checks = []
    ok = True
    for item in inputs:
        rel = safe_relpath(item["path"], "input")
        src = os.path.join(base_dir, rel)
        want = item["sha256"].strip().lower()
        if not os.path.isfile(src):
            checks.append({"what": "input: %s" % rel, "ok": False,
                           "detail": "file not found at %s" % src})
            ok = False
            continue
        got = sha256_file(src)
        if got != want:
            checks.append({"what": "input: %s" % rel, "ok": False,
                           "detail": "sha256 mismatch: recorded %s, found %s" % (want, got)})
            ok = False
        else:
            checks.append({"what": "input: %s" % rel, "ok": True,
                           "detail": "sha256 matches %s" % want})
    return checks, ok


def stage_inputs(inputs, base_dir, dest_root):
    for item in inputs:
        rel = safe_relpath(item["path"], "input")
        src = os.path.join(base_dir, rel)
        dst = os.path.join(dest_root, rel)
        os.makedirs(os.path.dirname(dst) or dest_root, exist_ok=True)
        shutil.copyfile(src, dst)


def run_command(claim, dest_root):
    """Run the claim's command inside dest_root. Returns (returncode, stdout, stderr, seconds, error)."""
    argv = shlex.split(claim["command"])
    if not argv:
        raise ClaimError("'command' is empty")
    workdir = workdir_rel(claim)
    cwd = dest_root if workdir == "." else os.path.join(dest_root, workdir)
    if not os.path.isdir(cwd):
        raise ClaimError("workdir '%s' does not exist after staging the inputs" % workdir)
    timeout = claim.get("timeout", DEFAULT_TIMEOUT)
    started = time.time()
    try:
        proc = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "", "", time.time() - started, "command timed out after %ss" % timeout
    except FileNotFoundError:
        return None, "", "", time.time() - started, "command not found: %s" % argv[0]
    return proc.returncode, proc.stdout, proc.stderr, time.time() - started, None


def tail(text, limit=300):
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    return "..." + text[-limit:]


def timestamp_hint(path):
    try:
        with open(path, "r", errors="replace") as f:
            head = f.read(4096)
    except OSError:
        return None
    m = TIMESTAMP_RE.search(head)
    return m.group(0) if m else None


def check_outputs(outputs, dest_root):
    """Compare each produced output with its recorded sha256. Returns (checks, ok, mismatched)."""
    checks = []
    ok = True
    mismatched = []
    for item in outputs:
        rel = safe_relpath(item["path"], "output")
        want = item["sha256"].strip().lower()
        produced = os.path.join(dest_root, rel)
        if not os.path.isfile(produced):
            checks.append({"what": "output: %s" % rel, "ok": False,
                           "detail": "the command did not produce this file"})
            ok = False
            mismatched.append((rel, produced, want, "missing"))
            continue
        got = sha256_file(produced)
        if got != want:
            checks.append({"what": "output: %s" % rel, "ok": False,
                           "detail": "sha256 mismatch: recorded %s, produced %s" % (want, got)})
            ok = False
            mismatched.append((rel, produced, want, got))
        else:
            checks.append({"what": "output: %s" % rel, "ok": True,
                           "detail": "sha256 matches %s" % want})
    return checks, ok, mismatched


def rerun_for_diagnosis(claim, base_dir, mismatched):
    """Run the claim a second time in a fresh directory to tell a flaky output from a wrong hash.

    Returns a list of extra checks that explain the mismatch.
    """
    checks = []
    second_root = tempfile.mkdtemp(prefix="verify_claim_run2_")
    try:
        stage_inputs(claim.get("inputs", []), base_dir, second_root)
        rc, _, err, _, run_error = run_command(claim, second_root)
        for rel, first_path, want, first_hash in mismatched:
            again = os.path.join(second_root, rel)
            if run_error or rc != claim.get("expect_exit", 0):
                continue
            if not os.path.isfile(again):
                continue
            second_hash = sha256_file(again)
            if second_hash != first_hash:
                detail = ("output is not deterministic: two runs of the same command produced "
                          "different bytes (%s vs %s)" % (first_hash[:12], second_hash[:12]))
                stamp = timestamp_hint(again)
                if stamp:
                    detail += "; the file contains a timestamp-like string (%s)" % stamp
                checks.append({"what": "determinism: %s" % rel, "ok": False, "detail": detail})
            else:
                checks.append({"what": "determinism: %s" % rel, "ok": True,
                               "detail": "two runs produced the same bytes (%s), so the recorded "
                                         "hash is wrong or the environment differs" % second_hash[:12]})
    finally:
        shutil.rmtree(second_root, ignore_errors=True)
    return checks


def verify(claim_path):
    """Run one claim file. Returns (result dict, exit code)."""
    try:
        return _verify(claim_path)
    except ClaimError as exc:
        return fail_result(os.path.basename(claim_path),
                           [{"what": "claim paths", "ok": False, "detail": str(exc)}])


def _verify(claim_path):
    checks = []
    try:
        with open(claim_path, "r", encoding="utf-8") as f:
            claim = json.load(f)
    except FileNotFoundError:
        return fail_result(claim_path, [{"what": "claim file", "ok": False,
                                         "detail": "no such file: %s" % claim_path}])
    except json.JSONDecodeError as exc:
        return fail_result(claim_path, [{"what": "claim file", "ok": False,
                                         "detail": "not valid JSON: %s" % exc}])

    claim_id = claim.get("id") if isinstance(claim, dict) else None
    claim_id = claim_id or os.path.basename(claim_path)

    try:
        check_claim_shape(claim)
    except ClaimError as exc:
        return fail_result(claim_id, [{"what": "claim shape", "ok": False, "detail": str(exc)}])

    base_dir = os.path.dirname(os.path.abspath(claim_path))
    root = claim.get("root")
    if root:
        base_dir = os.path.normpath(os.path.join(base_dir, root))

    reason = blocked_reason(claim["command"])
    if reason:
        return fail_result(claim_id, [{"what": "command safety", "ok": False,
                                       "detail": "refused, command not run: %s" % reason}])
    checks.append({"what": "command safety", "ok": True, "detail": "no blocked pattern matched"})

    input_checks, inputs_ok = check_inputs(claim["inputs"], base_dir)
    checks.extend(input_checks)
    if not inputs_ok:
        checks.append({"what": "run command", "ok": False,
                       "detail": "skipped: the inputs did not check out"})
        return fail_result(claim_id, checks)

    work = tempfile.mkdtemp(prefix="verify_claim_")
    try:
        stage_inputs(claim["inputs"], base_dir, work)
        rc, out, err, seconds, run_error = run_command(claim, work)
        expect = claim.get("expect_exit", 0)
        if run_error:
            checks.append({"what": "run command", "ok": False, "detail": run_error})
            return fail_result(claim_id, checks)
        if rc != expect:
            detail = "exit code %s, expected %s" % (rc, expect)
            if err.strip():
                detail += "; stderr: %s" % tail(err)
            elif out.strip():
                detail += "; stdout: %s" % tail(out)
            checks.append({"what": "run command", "ok": False, "detail": detail})
            return fail_result(claim_id, checks)
        checks.append({"what": "run command", "ok": True,
                       "detail": "exit code %s as expected in %s (%.2fs)" % (rc, work, seconds)})

        output_checks, outputs_ok, mismatched = check_outputs(claim["outputs"], work)
        checks.extend(output_checks)
        if not outputs_ok and mismatched:
            checks.extend(rerun_for_diagnosis(claim, base_dir, mismatched))
            outputs_ok = all(c["ok"] for c in checks)
        status = "PASS" if outputs_ok else "FAIL"
        return {"claim": claim_id, "status": status, "checks": checks}, (
            EXIT_PASS if status == "PASS" else EXIT_FAIL)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def fail_result(claim_id, checks):
    return {"claim": claim_id, "status": "FAIL", "checks": checks}, EXIT_FAIL


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Verify that a claim's outputs really come from its command.")
    ap.add_argument("--claim", required=True, help="path to claim.json")
    args = ap.parse_args(argv)
    result, code = verify(args.claim)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
