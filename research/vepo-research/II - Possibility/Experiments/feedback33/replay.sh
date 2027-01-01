#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B occupancy.py | diff - small.txt
python3.13 -B bit.py | diff - bit.txt
python3.13 -B upper.py | diff - upper.txt
python3.13 -B upper14.py | diff - upper14.txt
