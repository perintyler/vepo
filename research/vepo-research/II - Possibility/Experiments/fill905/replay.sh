#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test905.py"|diff - "$E/test.log"
(for key in 8 16;do for g in 1 2 3;do python3.13 -B "$E/fill905.py" "$key" "$g";done;done)|diff - "$E/main.log"
python3.13 -B "$E/brief905.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
