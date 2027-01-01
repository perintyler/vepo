#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B tiny.py | diff - tiny.txt
python3.13 -B lower.py | diff - lower.txt
python3.13 -B verifier.py 87 | diff - win.txt
python3.13 -B verifier.py 88 | diff - verify.txt
if [[ ${1:-} == regenerate ]]; then
    scratch=$(mktemp -d "${TMPDIR%/}/repair62.XXXXXXXX")
    cd "$scratch"
    python3.13 -B "$E/third.py" | diff - "$E/third.txt"
    python3.13 -B "$E/block.py" | diff - "$E/block.txt"
    cmp tree87.json "$E/tree87.json"
    cmp tree88.json "$E/tree88.json"
fi
