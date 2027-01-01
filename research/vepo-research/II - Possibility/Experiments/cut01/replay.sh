#!/bin/bash
set -euo pipefail
e="$(dirname "$0")"
for s in recheck validator1 validator2 native; do
  python3.13 -B "$e/$s.py" | cmp - "$e/$s.log"
done
python3.13 -B "$e/test_interval.py" | cmp - "$e/results.jsonl"
python3.13 -B "$e/project.py" | cmp - "$e/selected.txt"
python3.13 -B -m unittest discover -s "$e" -p test_search.py
