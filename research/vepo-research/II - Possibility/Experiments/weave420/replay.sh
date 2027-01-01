#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/weave420.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/tail420.py" "$@" |diff - "$E/tail.log"
python3.13 -B "$E/front420.py" "$@" |diff - "$E/front.log"
python3.13 -B "$E/focus420.py" "$@" |diff - "$E/focus.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
