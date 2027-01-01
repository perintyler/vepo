#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
D="$(mktemp -d "${TMPDIR%/}/search-replay.XXXXXXXX")"
echo "$D" >&2
(cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
python3.13 -B "$E/acquire.py" "$D" > "$D/sources.json" 2> "$D/reads.log"
cmp "$D/sources.json" "$E/sources.json"
cmp "$D/reads.log" "$E/acquisition.log"
python3.13 -B "$E/compare.py" "$D" "$D/winners.json" | diff - "$E/compare.log"
cmp "$D/winners.json" "$E/winners.json"
python3.13 -B "$E/ablate.py" "$D" | diff - "$E/ablate.log"
python3.13 -B -m unittest discover -s research/possibility -v
python3.13 -B research/possibility/line_edits.py 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf -k 5 | diff - "$E/cli.json"
