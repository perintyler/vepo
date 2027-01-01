#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/form710.py" |diff - "$E/main.log"
python3.13 -B "$E/greedy710.py" |diff - "$E/greedy.log"
python3.13 -B "$E/bound710.py" |diff - "$E/bound.log"
python3.13 -B "$E/double710.py" |diff - "$E/double.log"
python3.13 -B "$E/tiny710.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
