#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/index665.py" |diff - "$E/index.log"
python3.13 -B "$E/dd665.py" |diff - "$E/dd.log"
python3.13 -B "$E/more665.py" |diff - "$E/more.log"
python3.13 -B "$E/separate665.py" |diff - "$E/separate.log"
python3.13 -B "$E/toy665.py" |diff - "$E/toy.log"
python3.13 -B "$E/trace665.py" |diff - "$E/trace.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
