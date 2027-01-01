#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/real704.py" |diff - "$E/main.log"
python3.13 -B "$E/joint704.py" |diff - "$E/joint.log"
python3.13 -B "$E/tiny704.py" |diff - "$E/tiny.log"
python3.13 -B "$E/stats704.py" |diff - "$E/stats.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
