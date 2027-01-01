#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/order605.py" |diff - "$E/order.log"
python3.13 -B "$E/cert605.py" |diff - "$E/cert.log"
python3.13 -B "$E/tiny605.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
