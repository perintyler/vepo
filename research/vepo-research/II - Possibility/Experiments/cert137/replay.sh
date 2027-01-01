#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/proof.py" |diff - "$E/first.log"
python3.13 -B "$E/refine.py" |diff - "$E/second.log"
python3.13 -B "$E/greedy.py" |diff - "$E/third.log"
python3.13 -B "$E/early.py" |diff - "$E/fourth.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
