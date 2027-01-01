#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/span.py" |diff - "$E/first.log"
python3.13 -B "$E/blockdp.py" |diff - "$E/second.log"
python3.13 -B "$E/exchange.py" |diff - "$E/third.log"
python3.13 -B "$E/guard.py" |diff - "$E/guard.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
