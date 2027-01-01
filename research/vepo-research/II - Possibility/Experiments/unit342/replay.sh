#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/hints342.py" |diff - "$E/cuts.log"
python3.13 -B "$E/tiny342.py" |diff - "$E/tiny.log"
python3.13 -B "$E/unit342.py" |diff - "$E/main.log"
python3.13 -B "$E/fix342.py" |diff - "$E/fixed.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
