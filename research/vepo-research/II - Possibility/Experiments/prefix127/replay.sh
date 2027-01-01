#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env2"
python3.13 -B "$E/again.py" |diff - "$E/third.log"
python3.13 -B "$E/fold.py" |diff - "$E/fourth.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
