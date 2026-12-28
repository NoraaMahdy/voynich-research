#!/usr/bin/env bash
# AUTHOR: Instinct
# Entry point for GPT's independent T1 check.
#
#   bash scripts/run_gpt_t1_check.sh [OUT.txt]
#
# Runs from the repo root. The check needs inputs/ZL3b-n.txt and
# inputs/section-map-pages.csv; it prints deterministic text on stdout.
# With an OUT argument the output is also written there.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SCRIPT="outputs/2026-12-25/herbal-name-slot/gpt_t1_check.py"
if [ ! -f "$SCRIPT" ]; then
  echo "missing $SCRIPT (run from a checkout of this repo)" >&2
  exit 2
fi

if [ "$#" -ge 1 ] && [ -n "${1:-}" ]; then
  python3 "$SCRIPT" | tee "$1"
else
  python3 "$SCRIPT"
fi
