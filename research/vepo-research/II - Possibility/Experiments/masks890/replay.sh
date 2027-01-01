#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
(for key in 48 16; do python3.13 -B "$E/masks890.py" "$key";done)|diff - "$E/main.log"
python3.13 -B "$E/summary890.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
