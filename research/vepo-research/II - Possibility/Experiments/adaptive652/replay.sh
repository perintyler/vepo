#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/anchor652.py" |diff - "$E/main.log"
python3.13 -B "$E/join652.py" |diff - "$E/joint.log"
python3.13 -B "$E/upper652.py" |diff - "$E/upper.log"
python3.13 -B "$E/selector652.py" |diff - "$E/selector.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
