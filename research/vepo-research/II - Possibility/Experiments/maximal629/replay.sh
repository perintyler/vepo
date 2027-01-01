#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/data629.py" |diff - "$E/data.log"
python3.13 -B "$E/bdd629.py" |diff - "$E/bdd.log"
python3.13 -B "$E/packed629.py" |diff - "$E/packed.log"
python3.13 -B "$E/circuit629.py" |diff - "$E/main.log"
python3.13 -B "$E/apply629.py" |diff - "$E/apply.log"
python3.13 -B "$E/probe629.py" |diff - "$E/probe.log"
python3.13 -B "$E/test629.py" |diff - "$E/test.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
