#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/replace369.py" |diff - "$E/main.log"
python3.13 -B "$E/upper369.py" |diff - "$E/upper.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
