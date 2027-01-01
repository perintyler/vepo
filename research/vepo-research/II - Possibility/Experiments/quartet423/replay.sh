#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/quartet423.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/earlier423.py" "$@"|diff - "$E/earlier.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
