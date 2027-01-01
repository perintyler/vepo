#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny615.py" |diff - "$E/tiny.log"
python3.13 -B "$E/suite615.py" |diff - "$E/suite.log"
python3.13 -B "$E/split615.py" |diff - "$E/split.log"
python3.13 -B "$E/z615.py" |diff - "$E/native.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
