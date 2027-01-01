#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/subs612.py" |diff - "$E/subs.log"
python3.13 -B "$E/small612.py" |diff - "$E/small.log"
python3.13 -B "$E/branch612.py" |diff - "$E/branch.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
