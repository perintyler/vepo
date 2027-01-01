#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test886.py"|diff - "$E/test.log"
(for i in 80 64 48 32 24 16 8;do python3.13 -B "$E/strict886.py" "$i";done)|diff - "$E/main.log"
python3.13 -B "$E/brief886.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
