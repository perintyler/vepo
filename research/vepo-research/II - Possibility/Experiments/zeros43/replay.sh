#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
(cd ../unit39 && shasum -a 256 -c EVIDENCE.sha256)
python3.13 -B verify.py | diff - result.txt
