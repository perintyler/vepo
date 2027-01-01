#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/factorbuild614.py" |diff - "$E/factor.log"
python3.13 -B "$E/rank614.py" |diff - "$E/rank.log"
python3.13 -B "$E/native614.py" |diff - "$E/native.log"
python3.13 -B "$E/edge614.py" |diff - "$E/edge.log"
python3.13 -B "$E/tiny614.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
