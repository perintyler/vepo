#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny511.py" |diff - "$E/tiny.log"
python3.13 -B "$E/tinypacked.py" |diff - "$E/packedtest.log"
python3.13 -B "$E/packed511.py" |diff - "$E/packed.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
