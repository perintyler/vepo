#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
python3.13 -B "$E/arguments616.py" |diff - "$E/args.txt"
python3.13 -B research/possibility/mixed_callers.py $(cat "$E/args.txt") --verify-formatter |diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -p test_mixed_callers.py
PYTHONPATH="$PWD/research/possibility" python3.13 -B "$E/control616.py" |diff - "$E/control.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
