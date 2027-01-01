#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
if [[ $# == 0 ]]; then
    d=$(mktemp -d "${TMPDIR%/}/minimax59.XXXXXXXX")
    echo "$d" >&2
    python3.13 -B "$E/../obligations11/acquire.py" "$d" > "$d/sources.json"
    cmp "$d/sources.json" "$E/../obligations11/sources.json"
    set -- "$d"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
export PYTHONPATH="$E/../interdict58"
scratch=$(mktemp -d "${TMPDIR%/}/game59.XXXXXXXX")
cd "$scratch"
for run in inspect_game scope extract attack; do
    out=$run
    if [[ $run == inspect_game ]]; then out=details; fi
    python3.13 -B "$E/$run.py" "$1" | diff - "$E/$out.txt"
done
cmp game.json "$E/game.json"
cmp public.json "$E/public.json"
for run in game contingent verify; do
    python3.13 -B "$E/$run.py" | diff - "$E/$run.txt"
done
