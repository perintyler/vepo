#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
test "$#" = 4
python3.13 -B - "$E" "$@" <<'PY' |diff - "$E/first.log"
from unittest.mock import patch
import sys
sys.path.insert(0,sys.argv[1])
from weighted import run,Path,D
def compare(path,data):
    assert path==D/'weighted.json' and data==path.read_text()
with patch.object(Path,'write_text',compare):run(sys.argv[2:])
PY
python3.13 -B "$E/summarize.py" |diff - "$E/second.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
