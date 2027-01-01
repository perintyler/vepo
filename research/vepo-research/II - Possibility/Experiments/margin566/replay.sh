#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/margin566.py" |diff - "$E/main.log"
python3.13 -B "$E/alt566.py" |diff - "$E/alt.log"
python3.13 -B "$E/tiny566.py" |diff - "$E/tiny.log"
python3.13 -B "$E/fold566.py" |diff - "$E/fold.log"
python3.13 -B "$E/small566.py" |diff - "$E/small.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
