#!/bin/bash
# Registered-run launcher. Records every attempt (launch + exit) in runs/attempts.log.
# usage: launch_stage.sh <C1|MANUSCRIPT> <prereg_sha>
set -u
ulimit -s 65536 || { echo "cannot raise stack to 65536 KB"; exit 2; }
stage="$1"; sha="$2"
cd /downloads/colossus-prereg || exit 1
log="runs/stage-${stage}-v3.log"
binsha=$(sha256sum ./colossus | cut -d' ' -f1)
printf '%s\tLAUNCH\tstage=%s\tprereg=%s\tbinary=%s\tpid=%s\tstack_kb=%s\n' "$(date -Is)" "$stage" "$sha" "$binsha" "$$" "$(ulimit -s)" >> runs/attempts.log
echo "=== LAUNCH $(date -Is) stage=$stage prereg=$sha binary=$binsha stack_kb=$(ulimit -s)" >> "$log"
python3 rerun_colossus_prereg_v3.py --stage "$stage" --prereg-sha "$sha" >> "$log" 2>&1
rc=$?
res="none"
[ -f "runs/stage-$stage/results.json" ] && res=$(sha256sum "runs/stage-$stage/results.json" | cut -d' ' -f1)
printf '%s\tEXIT\trc=%s\tstage=%s\tresults=%s\n' "$(date -Is)" "$rc" "$stage" "$res" >> runs/attempts.log
