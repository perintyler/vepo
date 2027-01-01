#!/bin/bash
set -euo pipefail
e="$(dirname "$0")"
python3.13 -B "$e/trial.py" | cmp - "$e/first.jsonl"
python3.13 -B "$e/infer.py" | cmp - "$e/infer.log"
