#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/records659.py" |diff - "$E/record.log"
python3.13 -B "$E/unique659.py" |diff - "$E/unique.log"
python3.13 -B "$E/bound659.py" |diff - "$E/bounds.log"
python3.13 -B "$E/pack659.py" |diff - "$E/pack.log"
python3.13 -B "$E/mixed659.py" |diff - "$E/mixed.log"
python3.13 -B "$E/audit659.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
