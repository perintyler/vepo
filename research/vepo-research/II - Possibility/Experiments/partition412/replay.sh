#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/partition412.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/compile412.py" "$@"|diff - "$E/compile.log"
python3.13 -B "$E/tiny412.py"|diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
