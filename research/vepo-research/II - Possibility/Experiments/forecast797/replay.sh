#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test797.py"|diff - "$E/tiny.log"
python3.13 -B "$E/forecast797.py"|diff - "$E/scope.log"
python3.13 -B "$E/compare797.py"|diff - "$E/compare.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
