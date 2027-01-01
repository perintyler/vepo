#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny482.py"  |diff - "$E/tiny.log"
python3.13 -B "$E/scope482.py" "$@" |diff - "$E/scope.log"
python3.13 -B "$E/sparse482.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/confirm482.py" "$@" |diff - "$E/confirm.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
