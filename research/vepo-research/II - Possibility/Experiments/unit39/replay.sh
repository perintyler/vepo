#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
d=$(mktemp -d "${TMPDIR%/}/unit39.XXXXXXXX")
echo "$d" >&2
if python3.13 -B cluster.py > "$d/check" 2>&1; then exit 1; fi
grep -q '^OverflowError: work$' "$d/check"
diff <(sed '/^Traceback/,$d' check.txt) <(sed '/^Traceback/,$d' "$d/check")
python3.13 -B words.py | diff - direct.txt
