#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/parity225.py" |diff - "$E/check.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
