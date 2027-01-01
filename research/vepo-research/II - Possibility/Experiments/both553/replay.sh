#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/new553.py" |diff - "$E/new.log"
python3.13 -B "$E/pure553.py" |diff - "$E/pure.log"
python3.13 -B "$E/tiny553.py" |diff - "$E/tiny.log"
python3.13 -B "$E/proof553.py" |diff - "$E/proof.log"
python3.13 -B "$E/unit553.py" |diff - "$E/unit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
