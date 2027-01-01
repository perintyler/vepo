#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/probe220.py" |diff - "$E/probe.log"
python3.13 -B "$E/oracle220.py" |diff - "$E/first.log"
python3.13 -B "$E/learn220.py" |diff - "$E/second.log"
python3.13 -B "$E/tree220.py" |diff - "$E/third.log"
python3.13 -B "$E/tiny220.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
