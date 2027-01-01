#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny446.py" |diff - "$E/tiny.log"
python3.13 -B "$E/dag446.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/native446.py" "$@" |diff - "$E/native.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
