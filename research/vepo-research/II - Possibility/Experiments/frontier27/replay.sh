#!/bin/bash
set -euo pipefail
export PYTHONPATH="$PWD/research/possibility"
E="$(cd "$(dirname "$0")" && pwd)"
d=$(mktemp -d "${TMPDIR%/}/frontier27.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    python3.13 -B "$E/../search14/acquire.py" "$d" > "$d/index.json"
    cmp "$d/index.json" "$E/../search14/sources.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B brute.py | diff - brute.txt
python3.13 -B hidden.py | diff - hidden.txt
python3.13 -B real.py "${1:-$d}" "$d/results.json" | diff - real.txt
cmp results.json "$d/results.json"
