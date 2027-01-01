#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/syntax355.py" "$@" | diff - "$E/main.log"
python3.13 -B "$E/sites355.py" "$@" | diff - "$E/sites.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
