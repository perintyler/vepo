#!/bin/bash
set -euo pipefail
e="$(dirname "$0")"
python3.13 -B "$e/trial.py" | cmp - "$e/trial.jsonl"
python3.13 -B "$e/ends.py" | cmp - "$e/ends.jsonl"
python3.13 -B "$e/native.py" | cmp - "$e/native.log"
python3.13 -B -m unittest discover -s "$e" -p test_rank.py
python3.13 -B "$e/validator.py" | cmp - "$e/validator.log"
