#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/winner930.py" |diff - "$E/main.log"
python3.13 -B "$E/abl930.py" |diff - "$E/abl.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
