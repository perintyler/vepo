#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test892.py"|diff - "$E/test.log"
(for key in 48 16; do python3.13 -B "$E/panel892.py" "$key";done)|diff - "$E/main.log"
python3.13 -B "$E/brief892.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
