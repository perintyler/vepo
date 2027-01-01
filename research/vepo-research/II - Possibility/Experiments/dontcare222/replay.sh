#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/reduce222.py" |diff - "$E/reduce.log"
python3.13 -B "$E/lower222.py" |diff - "$E/bound.log"
python3.13 -B "$E/tiny222.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
