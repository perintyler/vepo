#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/prove.py" |diff - "$E/first.log"
python3.13 -B "$E/second.py" |diff - "$E/second.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
