#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/profile195.py" |diff - "$E/structure.log"
python3.13 -B "$E/tiny195.py" |diff - "$E/tiny.log"
python3.13 -B "$E/real195.py" |diff - "$E/first.log"
python3.13 -B "$E/audit195.py" |diff - "$E/second.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
