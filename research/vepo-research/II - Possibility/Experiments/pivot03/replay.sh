#!/bin/bash
set -euo pipefail
e="$(dirname "$0")"
python3.13 -B -m unittest discover -s "$e" -p test_pivot.py
python3.13 -B "$e/run.py" | cmp - "$e/run.jsonl"
python3.13 -B "$e/refine.py" | cmp - "$e/refined.jsonl"
python3.13 -B "$e/validate.py"
python3.13 -B "$e/bytes_check.py" | cmp - "$e/bytes.log"
