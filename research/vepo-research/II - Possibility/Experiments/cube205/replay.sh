#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny205.py" |diff - "$E/tiny.log"
python3.13 -B "$E/real205.py" |diff - "$E/first.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
