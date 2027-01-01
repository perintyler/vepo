#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
test "$#" = 4
python3.13 -B - "$E" "$@" <<'PY' |diff - "$E/first.log"
import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from integrity import ingest,E
from unittest.mock import patch
def compare(path,data):
    assert path==E/'integrity.json' and data==path.read_text()
with patch.object(Path,'write_text',compare):ingest(sys.argv[2:])
PY
python3.13 -B "$E/extensions.py" | diff - "$E/second.log"
python3.13 -B "$E/direct144.py" "$@" | diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
