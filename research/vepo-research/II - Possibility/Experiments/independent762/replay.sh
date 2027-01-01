#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/check762.py" |diff - "$E/check.log"
python3.13 -B "$E/audit762.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
