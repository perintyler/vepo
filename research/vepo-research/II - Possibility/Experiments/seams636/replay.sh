#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/scan636.py" "$@" |diff - "$E/scan.log"
python3.13 -B "$E/proof636.py" "$@" |diff - "$E/proof.log"
python3.13 -B "$E/repair636.py" "$@" |diff - "$E/repair.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
