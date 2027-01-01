#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
D="$(mktemp -d "${TMPDIR%/}/sensitivity-replay.XXXXXXXX")"
echo "$D" >&2
(cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
python3.13 -B "$E/../search14/acquire.py" "$D" > "$D/sources.json"
cmp "$D/sources.json" "$E/../search14/sources.json"
for task in trial movement second verify accounting
do
    python3.13 -B "$E/$task.py" "$D" | diff - "$E/$task.txt"
done
