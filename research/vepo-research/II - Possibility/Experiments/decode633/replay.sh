#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/support633.py" |diff - "$E/main.log"
python3.13 -B "$E/table633.py" |diff - "$E/table.log"
python3.13 -B "$E/tree633.py" |diff - "$E/tree.log"
python3.13 -B "$E/check633.py" |diff - "$E/check.log"
python3.13 -B "$E/domain633.py" |diff - "$E/domain.log"
python3.13 -B "$E/tiny633.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
