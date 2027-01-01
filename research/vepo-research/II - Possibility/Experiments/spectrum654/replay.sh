#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/joined654.py" |diff - "$E/joined.log"
python3.13 -B "$E/tiny654.py" |diff - "$E/tiny.log"
python3.13 -B "$E/match654.py" |diff - "$E/match.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
