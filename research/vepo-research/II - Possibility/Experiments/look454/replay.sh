#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/verify454.py"|diff - "$E/verify.log"
python3.13 -B "$E/look454.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/sample454.py" "$@"|diff - "$E/sample.log"
cd "$E"; shasum -a 256 -c EVIDENCE.sha256
