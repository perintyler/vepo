#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/observer640.py" |diff - "$E/obs.log"
python3.13 -B "$E/count640.py" |diff - "$E/main.log"
python3.13 -B "$E/cache640.py" |diff - "$E/cache.log"
python3.13 -B "$E/product640.py" |diff - "$E/product.log"
python3.13 -B "$E/signed640.py" |diff - "$E/signed.log"
python3.13 -B "$E/tiny640.py" |diff - "$E/tiny.log"
python3.13 -B "$E/reorder640.py" |diff - "$E/order.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
