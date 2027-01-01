#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/reverse162.py" |diff - "$E/second.log"
python3.13 -B "$E/verify162.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
