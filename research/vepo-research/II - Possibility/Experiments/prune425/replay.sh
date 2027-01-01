#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/trim425.py" "$@"|diff - "$E/trim.log"
python3.13 -B "$E/threshold425.py" "$@"|diff - "$E/threshold.log"
python3.13 -B "$E/find425.py" "$@"|diff - "$E/find.log"
python3.13 -B "$E/tiny425.py" "$@"|diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
