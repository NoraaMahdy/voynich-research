#!/usr/bin/env python3
"""verify_claim.py — check that a claim's output files really come from its command.

A claim is a JSON file: an id, one command, the input files with their sha256,
and the output files with their sha256. The tool checks the inputs, copies them
into a fresh temporary directory, runs the command there, and compares the
sha256 of every output.

    python3 verify_claim.py --claim claim.json

Prints one JSON result. Exit code 0 = PASS, 3 = FAIL.

Claim format (paths are relative to the claim's root, which defaults to the
claim file's own directory; "expect_exit" and "timeout" are optional):

    {
      "id": "name of the claim",
      "command": "python3 pkg/pipeline.py compare",
      "workdir": ".",                      optional, cwd for the command
      "root": "..",                        optional, must stay inside the claim
                                           directory or its repository
      "expect_exit": 0,                    optional, default 0
      "timeout": 120,                      optional, seconds
      "inputs":  [{"path": "pkg/pipeline.py", "sha256": "..."}],
      "outputs": [{"path": "pkg/out/refusal.json", "sha256": "..."}]
    }

What this tool is not: a sandbox. It runs the command in a temporary directory
and compares the temporary tree and the claim root before and after the run, so
a write outside the declared outputs is detected afterwards. It does not stop a
program from writing anywhere on the machine, and it does not isolate the
network.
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
SNAPSHOT_CAP = 20000
IGNORED_DIRS = {"__pycache__", ".git"}

# Commands refused before anything runs. Each entry is (pattern, reason).
# This list is a second line, not the main guard: the command must also be a
# script from the claim (see ALLOWED_PROGRAMS / check_command_policy), and the
# tree is compared after the run.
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
    (re.compile(r"\bkill\s+(-9\s+)?-1\b"),
     "killing every process"),
]

# The command runs one script from the claim, never inline code.
ALLOWED_PROGRAMS = {"python3", "python", "bash", "sh", "node"}
INLINE_FLAGS = {"-c", "-e", "-p", "-m", "--eval", "--print"}
SHELL_META_RE = re.compile(r"[|;&<>`]|\$\(")

TIMESTAMP_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2})?"          # 2026-12-26T16:33:01
    r"|\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun) [A-Z][a-z]{2} +\d{1,2} \d{2}:\d{2}:\d{2} \d{4}\b"  # ctime
    r"|\b1[6-9]\d{8}\b"                                    # unix epoch seconds
)

ISOLATION_NOTE = ("not a sandbox: writes outside the temporary directory are not "
                  "prevented; the temporary tree and the claim root are compared "
                  "before and after the run, so such a change is reported after it "
                  "happened")


class ClaimError(Exception):
    """A claim that cannot be run at all (bad shape, unsafe path, unsafe command)."""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def is_within(path, base):
    try:
        path = os.path.realpath(path)
        base = os.path.realpath(base)
        return os.path.commonpath([path, base]) == base
    except ValueError:
        return False


def find_repo_root(start):
    cur = os.path.realpath(start)
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def resolve_root(claim_path, claim):
    """The base directory for the claim's paths. Must stay inside the claim
    file's directory, or inside that directory's repository."""
    claim_dir = os.path.dirname(os.path.abspath(claim_path))
    raw = claim.get("root")
    if raw is None:
        return claim_dir
    if not isinstance(raw, str) or not raw.strip():
        raise ClaimError("'root' must be a non-empty string when given")
    if os.path.isabs(raw) or re.match(r"^[A-Za-z]:", raw):
        raise ClaimError("'root' must be relative to the claim file, not absolute ('%s')" % raw)
    root = os.path.realpath(os.path.join(claim_dir, raw))
    allowed = [os.path.realpath(claim_dir)]
    repo = find_repo_root(claim_dir)
    if repo:
        allowed.append(repo)
    if not any(is_within(root, base) for base in allowed):
        raise ClaimError("root '%s' resolves to %s, which is outside the claim directory %s "
                         "and outside its repository" % (raw, root, claim_dir))
    return root


def member_relpath(root, path, what):
    """A relative path that stays inside root. Absolute paths and escapes are refused."""
    if not isinstance(path, str) or not path.strip():
        raise ClaimError("%s: path must be a non-empty string" % what)
    p = path.strip().replace("\\", "/")
    if os.path.isabs(p) or re.match(r"^[A-Za-z]:", p):
        raise ClaimError("%s: '%s' is absolute; use a path relative to the claim's root" % (what, path))
    rel = os.path.normpath(p)
    if rel == "." or rel == ".." or rel.startswith("../"):
        raise ClaimError("%s: '%s' points outside the claim's root" % (what, path))
    target = os.path.realpath(os.path.join(root, rel))
    if not is_within(target, root):
        raise ClaimError("%s: '%s' resolves outside the claim's root (%s)" % (what, path, target))
    return rel


def workdir_rel(claim, root):
    """The command's cwd, relative to the claim's root. '.' means the root itself."""
    wd = claim.get("workdir")
    if wd is None or str(wd).strip() in ("", "."):
        return "."
    return member_relpath(root, wd, "workdir")


def check_claim_shape(claim):
    if not isinstance(claim, dict):
        raise ClaimError("claim must be a JSON object")
    if not isinstance(claim.get("command"), str) or not claim["command"].strip():
        raise ClaimError("claim needs a non-empty 'command' string")
    for key in ("inputs", "outputs"):
        value = claim.get(key)
        if value is None:
            raise ClaimError("claim needs '%s' (a list; outputs must have at least one entry)" % key)
        if not isinstance(value, list):
            raise ClaimError("'%s' must be a list" % key)
        for i, item in enumerate(value):
            if not isinstance(item, dict):
                raise ClaimError("%s[%d] must be an object" % (key, i))
            if not isinstance(item.get("path"), str) or not item["path"].strip():
                raise ClaimError("%s[%d].path must be a non-empty string" % (key, i))
            digest = item.get("sha256")
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest.strip()):
                raise ClaimError("%s[%d].sha256 must be a 64-character hex digest" % (key, i))
    if not claim["outputs"]:
        raise ClaimError("claim has no outputs: there is nothing to verify, so it cannot pass")
    expect_exit = claim.get("expect_exit", 0)
    if not isinstance(expect_exit, int):
        raise ClaimError("'expect_exit' must be an integer")
    timeout = claim.get("timeout", DEFAULT_TIMEOUT)
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ClaimError("'timeout' must be a positive number of seconds")


def blocked_reason(command):
    for pattern, reason in BLOCKED_PATTERNS:
        if pattern.search(command):
            return reason
    return None


def check_command_string(command):
    if SHELL_META_RE.search(command):
        raise ClaimError("shell metacharacters (| ; & < > ` or $( ) are not allowed in the "
                         "command; put the steps in a script inside the package")


def check_command_policy(argv, dest_root):
    """The command must run a script file from the claim, never inline code."""
    prog = os.path.basename(argv[0])
    if prog not in ALLOWED_PROGRAMS:
        raise ClaimError("only a script interpreter may run the claim (%s); got '%s'"
                         % (", ".join(sorted(ALLOWED_PROGRAMS)), argv[0]))
    for arg in argv[1:]:
        if arg in INLINE_FLAGS or arg.startswith("--eval="):
            raise ClaimError("inline code is not allowed ('%s'): the command must run a "
                             "script file from the claim" % arg)
        if len(arg) > 2 and (arg.startswith("-c") or arg.startswith("-e")):
            raise ClaimError("inline code is not allowed ('%s')" % arg)
        if "\n" in arg or "\r" in arg:
            raise ClaimError("inline code is not allowed (an argument contains a newline)")
    script = next((a for a in argv[1:] if not a.startswith("-")), None)
    if script is None:
        raise ClaimError("the command must name a script file, e.g. 'python3 pkg/run.py'")
    if os.path.isabs(script) or re.match(r"^[A-Za-z]:", script):
        raise ClaimError("the script path must be relative to the claim's root, not absolute")
    rel = os.path.normpath(script)
    if rel == ".." or rel.startswith("../"):
        raise ClaimError("the script path points outside the claim's root")
    if not os.path.isfile(os.path.join(dest_root, rel)):
        raise ClaimError("the script '%s' is not one of the claim's inputs (not found in "
                         "the sandbox)" % script)
    return rel


def snapshot_tree(root, cap=SNAPSHOT_CAP):
    """(path -> (size, mtime_ns)) for every file under root. Returns (entries, truncated)."""
    entries = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]
        for name in filenames:
            if name.endswith(".pyc"):
                continue
            full = os.path.join(dirpath, name)
            try:
                st = os.lstat(full)
            except OSError:
                continue
            entries[os.path.relpath(full, root)] = (st.st_size, st.st_mtime_ns)
            if len(entries) > cap:
                return entries, True
    return entries, False


def diff_snapshots(before, after, allowed):
    problems = []
    for rel, sig in sorted(after.items()):
        if rel in allowed:
            continue
        if rel not in before:
            problems.append("%s (new file)" % rel)
        elif before[rel] != sig:
            problems.append("%s (changed)" % rel)
    for rel in sorted(before):
        if rel not in after and rel not in allowed:
            problems.append("%s (deleted)" % rel)
    return problems


def check_inputs(inputs, root):
    """Return (checks, ok). Every input must exist and match its recorded sha256."""
    checks = []
    ok = True
    for item in inputs:
        rel = member_relpath(root, item["path"], "input")
        src = os.path.join(root, rel)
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


def stage_inputs(inputs, root, dest_root):
    for item in inputs:
        rel = member_relpath(root, item["path"], "input")
        src = os.path.join(root, rel)
        dst = os.path.join(dest_root, rel)
        os.makedirs(os.path.dirname(dst) or dest_root, exist_ok=True)
        shutil.copyfile(src, dst)


def run_command(claim, root, dest_root):
    """Run the claim's command inside dest_root. Returns (returncode, stdout, stderr, seconds, error)."""
    argv = shlex.split(claim["command"])
    if not argv:
        raise ClaimError("'command' is empty")
    workdir = workdir_rel(claim, root)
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


def check_outputs(outputs, root, dest_root):
    """Compare each produced output with its recorded sha256. Returns (checks, ok, mismatched)."""
    checks = []
    ok = True
    mismatched = []
    for item in outputs:
        rel = member_relpath(root, item["path"], "output")
        want = item["sha256"].strip().lower()
        produced = os.path.join(dest_root, rel)
        if not is_within(produced, dest_root):
            checks.append({"what": "output: %s" % rel, "ok": False,
                           "detail": "the produced path resolves outside the sandbox"})
            ok = False
            continue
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


def rerun_for_diagnosis(claim, root, mismatched):
    """Run the claim a second time in a fresh directory to tell a flaky output from a wrong hash."""
    checks = []
    second_root = tempfile.mkdtemp(prefix="verify_claim_run2_")
    try:
        stage_inputs(claim.get("inputs", []), root, second_root)
        rc, _, _, _, run_error = run_command(claim, root, second_root)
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
        root = resolve_root(claim_path, claim)
        workdir_rel(claim, root)
        for item in claim["inputs"]:
            member_relpath(root, item["path"], "input")
        for item in claim["outputs"]:
            member_relpath(root, item["path"], "output")
        check_command_string(claim["command"])
    except ClaimError as exc:
        return fail_result(claim_id, [{"what": "claim shape and paths", "ok": False,
                                       "detail": str(exc)}])

    reason = blocked_reason(claim["command"])
    if reason:
        return fail_result(claim_id, [{"what": "command safety", "ok": False,
                                       "detail": "refused, command not run: %s" % reason}])
    checks.append({"what": "command safety", "ok": True, "detail": "no blocked pattern matched"})
    checks.append({"what": "isolation", "ok": True, "detail": ISOLATION_NOTE})

    input_checks, inputs_ok = check_inputs(claim["inputs"], root)
    checks.extend(input_checks)
    if not inputs_ok:
        checks.append({"what": "run command", "ok": False,
                       "detail": "skipped: the inputs did not check out"})
        return fail_result(claim_id, checks)

    work = tempfile.mkdtemp(prefix="verify_claim_")
    try:
        stage_inputs(claim["inputs"], root, work)
        argv = shlex.split(claim["command"])
        try:
            script = check_command_policy(argv, work)
        except ClaimError as exc:
            checks.append({"what": "command policy", "ok": False, "detail": str(exc)})
            return fail_result(claim_id, checks)
        checks.append({"what": "command policy", "ok": True,
                       "detail": "runs the script '%s' from the claim, no inline code" % script})

        declared = {member_relpath(root, item["path"], "output") for item in claim["outputs"]}
        sandbox_before, sandbox_truncated = snapshot_tree(work)
        root_before, root_truncated = snapshot_tree(root)

        rc, out, err, seconds, run_error = run_command(claim, root, work)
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

        sandbox_after, _ = snapshot_tree(work)
        extra = diff_snapshots(sandbox_before, sandbox_after, declared)
        checks.append({"what": "sandbox tree", "ok": not extra,
                       "detail": "only the declared outputs changed" if not extra else
                                 "changed outside the declared outputs: " + "; ".join(extra[:8])})
        root_after, _ = snapshot_tree(root)
        leaked = diff_snapshots(root_before, root_after, set())
        root_detail = ("nothing under the claim root changed" if not leaked else
                       "the claim root changed during the run: " + "; ".join(leaked[:8]))
        if root_truncated:
            root_detail += " (claim root snapshot capped at %d files)" % SNAPSHOT_CAP
        checks.append({"what": "claim root unchanged", "ok": not leaked, "detail": root_detail})

        output_checks, outputs_ok, mismatched = check_outputs(claim["outputs"], root, work)
        checks.extend(output_checks)
        if not outputs_ok and mismatched:
            checks.extend(rerun_for_diagnosis(claim, root, mismatched))
        status = "PASS" if all(c["ok"] for c in checks) else "FAIL"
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
