#!/bin/bash
set -euo pipefail
e="$(dirname "$0")"
python3.13 -B -m unittest discover -s "$e"
python3.13 -B "$e/trial.py" | cmp - "$e/trial.jsonl"
python3.13 -B "$e/native.py" | tail -n +3 | diff - <(tail -n +3 "$e/native.log")
python3.13 -B "$e/failure.py"
