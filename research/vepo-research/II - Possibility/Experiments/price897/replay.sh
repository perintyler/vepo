#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test897.py"|diff - "$E/test.log"
(for key in 48 64 80 32 24 8 16;do python3.13 -B "$E/price897.py" "$key";done)|diff - "$E/main.log"
python3.13 -B "$E/brief897.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
