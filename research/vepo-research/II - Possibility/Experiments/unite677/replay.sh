#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/unite677.py" |diff - "$E/main.log"
python3.13 -B "$E/probe677.py" |diff - "$E/probe.log"
python3.13 -B "$E/vary677.py" |diff - "$E/vary.log"
python3.13 -B "$E/visible677.py" |diff - "$E/visible.log"
python3.13 -B "$E/unique677.py" |diff - "$E/unique.log"
python3.13 -B "$E/orient677.py" |diff - "$E/orient.log"
python3.13 -B "$E/tiny677.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
