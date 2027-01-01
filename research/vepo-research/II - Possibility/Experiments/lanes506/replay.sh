#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny506.py" |diff - "$E/tiny.log"
python3.13 -B "$E/lanes506.py" |diff - "$E/main.log"
python3.13 -B "$E/real506.py" |diff - "$E/oracle.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
