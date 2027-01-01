#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/truth739.py" |diff - "$E/tiny.log"
python3.13 -B "$E/series739.py" |diff - "$E/scope.log"
python3.13 -B "$E/ratios739.py" |diff - "$E/ratios.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
