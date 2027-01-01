#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny464.py"|diff - "$E/tiny.log"
python3.13 -B "$E/weight464.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/native464.py" "$@"|diff - "$E/native.log"
cd "$E"; shasum -a 256 -c EVIDENCE.sha256
