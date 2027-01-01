#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/fast651.py" |diff - "$E/main.log"
python3.13 -B "$E/prove651.py" |diff - "$E/proof.log"
python3.13 -B "$E/strength651.py" |diff - "$E/strong.log"
python3.13 -B "$E/relax651.py" |diff - "$E/relax.log"
python3.13 -B "$E/test651.py" |diff - "$E/tiny.log"
python3.13 -B "$E/wit651.py" |diff - "$E/witness.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
