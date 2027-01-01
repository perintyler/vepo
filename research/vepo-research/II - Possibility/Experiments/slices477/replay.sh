#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny477.py"|diff - "$E/tiny.log"
d=$(mktemp -d "$TMPDIR/slices.XXXXXXXX")
if python3.13 -B "$E/keep477.py" "$@" > "$d/out" 2>"$d/err";then exit 1;fi
grep 'OverflowError: outer' "$d/err"
diff "$d/out" "$E/keep.log"
grep -v '^menus ' "$d/out"|diff - "$E/main.log"
python3.13 -B "$E/confirm477.py" "$@"|diff - "$E/confirm.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256;shasum -a 256 -c dependencies
