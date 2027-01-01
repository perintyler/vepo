#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/order632.py" |diff - "$E/main.log"
python3.13 -B "$E/core632.py" |diff - "$E/core.log"
python3.13 -B "$E/hit632.py" |diff - "$E/hit.log"
python3.13 -B "$E/link632.py" |diff - "$E/link.log"
python3.13 -B "$E/opt632.py" |diff - "$E/opt.log"
python3.13 -B "$E/flip632.py" |diff - "$E/flip.log"
python3.13 -B "$E/combine632.py" |diff - "$E/combine.log"
python3.13 -B "$E/favor632.py" |diff - "$E/favor.log"
python3.13 -B "$E/tiny632.py" |diff - "$E/tiny.log"
python3.13 -B "$E/bound632.py" |diff - "$E/bound.log"
python3.13 -B "$E/stream632.py" |diff - "$E/stream.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
