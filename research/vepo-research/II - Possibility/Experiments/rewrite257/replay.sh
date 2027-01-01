#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny257.py" |diff - "$E/tiny.log"
z=$(mktemp)
trap 'rm -f "$z"' EXIT
if python3.13 -B "$E/rewrite257.py" "$@" 2>"$z" | diff - "$E/main.log"; then exit 1; else test "${PIPESTATUS[*]}" = "1 0"; fi
grep -F 'OverflowError: cumulative ordering limit on inserted' "$z"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
