#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
D="$(mktemp -d "${TMPDIR%/}/obligation-replay.XXXXXXXX")"
echo "$D" >&2
(cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
python3.13 -B "$E/acquire.py" "$D" > "$D/sources.json" 2> "$D/acquisition.log"
cmp "$D/sources.json" "$E/sources.json"
cmp "$D/acquisition.log" "$E/acquisition.log"
(cd "$E" && python3.13 -B check.py "$D" "$D") | diff - "$E/checks.txt"
for path in "$E"/*.z; do
  python3.13 -B - "$path" "$D/$(basename "$path")" <<'PY'
from pathlib import Path
import sys,zlib
a,b=[zlib.decompress(Path(p).read_bytes()) for p in sys.argv[1:]]
assert a==b
PY
done
python3.13 -B "$E/native.py" "$D"
