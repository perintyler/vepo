#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B project.py | diff - result.txt
python3.13 -B check.py | diff - check.txt
