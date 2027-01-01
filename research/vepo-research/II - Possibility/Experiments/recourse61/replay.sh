#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
for r in early verify peel; do python3.13 -B "$r.py" | diff - "$r.txt"; done
