#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/vary422.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/four422.py" "$@" |diff - "$E/four.log"
python3.13 -B "$E/deep422.py" "$@" |diff - "$E/deep.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
