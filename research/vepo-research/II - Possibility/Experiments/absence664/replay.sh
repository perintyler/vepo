#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/direct664.py" |diff - "$E/direct.log"
python3.13 -B "$E/truth664.py" |diff - "$E/truth.log"
python3.13 -B "$E/omit664.py" |diff - "$E/omit.log"
python3.13 -B "$E/reduce664.py" |diff - "$E/reduce.log"
python3.13 -B "$E/func664.py" |diff - "$E/func.log"
python3.13 -B "$E/verify664.py" |diff - "$E/verify.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
