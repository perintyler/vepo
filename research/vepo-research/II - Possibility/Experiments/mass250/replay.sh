#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny250.py" |diff - "$E/tiny.log"
python3.13 -B "$E/mass250.py" "$@" 2>&1 >/dev/null |grep -F 'OverflowError: cumulative ordering limit on tally' && test "${PIPESTATUS[0]}" = 1
cd "$E";shasum -a 256 -c EVIDENCE.sha256
