#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny252.py" |diff - "$E/tiny.log"
python3.13 -B "$E/shape252.py" "$@" |diff - "$E/main.log"
head -1 "$E/main.log" | diff - "$E/instance.json"
z=$(mktemp)
trap 'rm -f "$z"' EXIT
for run in fixed252-final degree252-degree; do
if python3.13 -B "$E/${run%-*}.py" 2>"$z" | diff - "$E/${run#*-}.log"; then exit 1; else test "${PIPESTATUS[*]}" = "1 0"; fi
grep -F 'OverflowError: cumulative ordering limit on join' "$z"
done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
