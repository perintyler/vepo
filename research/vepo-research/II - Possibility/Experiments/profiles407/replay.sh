#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/profiles407.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/witness407.py" "$@"|diff - "$E/witness.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
