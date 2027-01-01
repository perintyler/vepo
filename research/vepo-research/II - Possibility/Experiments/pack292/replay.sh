#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pack292.py" "$1" |diff - "$E/main.log"
sed -n 's/^recipe //p' "$E/main.log"|diff - "$E/route.json"
python3.13 -B "$E/verify292.py" "$1" "$E/route.json" |diff - "$E/verify.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
