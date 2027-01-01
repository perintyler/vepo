#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B - "$E" <<'PY' |diff - "$E/first.log"
from unittest.mock import patch
import sys
sys.path.insert(0,sys.argv[1])
from poset import run,Path,E145
def compare(path,data):
    assert path==E145/'raw.json' and data==path.read_text()
with patch.object(Path,'write_text',compare):run()
PY
python3.13 -B "$E/ideal.py" |diff - "$E/second.log"
python3.13 -B "$E/lifted2.py" |diff - "$E/fourth.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
