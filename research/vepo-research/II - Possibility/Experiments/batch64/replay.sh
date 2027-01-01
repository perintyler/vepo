#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B tiny.py | diff - tiny.txt
python3.13 -B real.py 0 | diff - zero.txt
for i in 1 2;do python3.13 -B real.py "$i" | diff - "$i.txt"; done
python3.13 -B check.py | diff - check.txt
