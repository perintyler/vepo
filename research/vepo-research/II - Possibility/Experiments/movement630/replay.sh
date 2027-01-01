#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/joint630.py" |diff - "$E/joint.log"
python3.13 -B "$E/move630.py" |diff - "$E/move.log"
python3.13 -B "$E/back630.py" |diff - "$E/back.log"
python3.13 -B "$E/narrow630.py" |diff - "$E/narrow.log"
python3.13 -B "$E/proof630.py" |diff - "$E/proof.log"
python3.13 -B "$E/tiny630.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
