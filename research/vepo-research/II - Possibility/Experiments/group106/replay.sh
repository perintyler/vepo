#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/control.py" |diff - "$E/control.log"
python3.13 -B "$E/group.py"|diff - "$E/first.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
