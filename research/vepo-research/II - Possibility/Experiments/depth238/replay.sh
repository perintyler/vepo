#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/wires238.py" |diff - "$E/main.log"
python3.13 -B "$E/chain238.py" |diff - "$E/chain.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
