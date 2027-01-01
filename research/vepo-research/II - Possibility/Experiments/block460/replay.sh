#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny460.py"|diff - "$E/tiny.log"
d=$(mktemp -d "$TMPDIR/support.XXXXXXXX")
if python3.13 -B "$E/block460.py" "$@" > "$d/log" 2> "$d/err";then exit 1;fi
diff "$d/log" "$E/main.log"
grep 'OverflowError: lanes' "$d/err"
cd "$E"; shasum -a 256 -c EVIDENCE.sha256
