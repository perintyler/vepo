#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/instance366.py" "$@" | diff - "$E/instance.log"
python3.13 -B "$E/tiny366.py" | diff - "$E/tiny.log"
python3.13 -B "$E/context366.py" | diff - "$E/main.log"
cd "$E"; shasum -a 256 -c EVIDENCE.sha256
