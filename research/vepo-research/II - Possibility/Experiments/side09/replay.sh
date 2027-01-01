#!/bin/bash
set -euo pipefail
e="$(dirname "$0")"
python3.13 -B "$e/solve.py" | cmp - "$e/results.txt"
python3.13 -B "$e/capacity.py" | cmp - "$e/check.log"
