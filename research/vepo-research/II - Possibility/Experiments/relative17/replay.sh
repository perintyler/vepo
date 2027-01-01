#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
D="$(mktemp -d "${TMPDIR%/}/relative-replay.XXXXXXXX")"
echo "$D" >&2
(cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
python3.13 -B "$E/../search14/acquire.py" "$D" > "$D/sources.json"
cmp "$D/sources.json" "$E/../search14/sources.json"
python3.13 -B "$E/native.py" "$D" "$D" > "$D/native.txt" 2> "$D/native.log"
cmp "$D/files.json" "$E/files.json"
python3.13 -B - "$D" "$E" <<'PY'
from pathlib import Path
import json,sys
a,b=[json.loads((Path(d)/'answers.json').read_text()) for d in sys.argv[1:]]
for x in (a,b): del x['head']
assert a==b
PY
python3.13 -B "$E/test_family.py" "$D" "$D/stress.json" | diff - "$E/trials.txt"
cmp "$D/stress.json" "$E/stress.json"
python3.13 -B "$E/confirm.py" "$D" "$(head -1 "$D/native.log")" "$(awk '/^fixture/ {print $2}' "$D/native.txt")" "$D" | diff - "$E/confirm.log"
