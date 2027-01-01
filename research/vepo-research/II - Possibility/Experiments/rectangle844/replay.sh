#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test844.py" |diff - "$E/test.log"
python3.13 -B "$E/panel844.py" |diff - "$E/main.log"
python3.13 -B "$E/brief844.py" |diff - "$E/brief.log"
python3.13 -B "$E/outer844.py" |diff - "$E/outer.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
