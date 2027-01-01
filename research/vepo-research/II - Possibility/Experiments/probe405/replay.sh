#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/probe405.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/emit405.py" "$@" |diff - "$E/emit.log"
python3.13 -B "$E/tiny405.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
