#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny469.py"|diff - "$E/tiny.log"
python3.13 -B "$E/branch469.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/verify469.py" "$@"|diff - "$E/audit.log"
PYTHONPATH="$E:$PYTHONPATH" python3.13 -B - "$E" <<'PY'
from dual468 import inputs,Path,ast
import sys
a=ast.literal_eval((Path(sys.argv[1])/"audit.log").read_text().split('floor ')[1].splitlines()[0])
assert a==inputs()[2]
PY
cd "$E";shasum -a 256 -c EVIDENCE.sha256;shasum -a 256 -c dependencies
