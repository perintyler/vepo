#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
python3.13 -B "$E/arguments627.py" |diff - "$E/args.txt"
python3.13 -B research/possibility/grounded_callers.py $(cat "$E/args.txt") --verify-formatter |diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -p test_grounded_callers.py
source "$E/env"
python3.13 -B "$E/readercheck627.py" |diff - "$E/reader.log"
python3.13 -B "$E/control627.py" |diff - "$E/control.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
