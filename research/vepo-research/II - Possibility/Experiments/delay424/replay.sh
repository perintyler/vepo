#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/delay424.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/reverse424.py" "$@"|diff - "$E/reverse.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
