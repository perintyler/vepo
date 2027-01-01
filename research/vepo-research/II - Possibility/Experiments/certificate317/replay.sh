#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
python3.13 -B "$E/tiny317.py" |diff - "$E/tiny.log"
python3.13 -B "$E/proof317.py" "$E/data.json" |diff - "$E/first.log"
python3.13 -B "$E/bound317.py" "$E/data.json" |diff - "$E/bound.log"
if [ "$#" -gt 0 ];then
  source "$E/env"
  tmp=$(mktemp -d "${TMPDIR:?}/cert317.XXXXXX")
  python3.13 -B "$E/emit317.py" "$1" "$tmp" |diff - "$E/inputs.log"
  cmp "$E/data.json" "$tmp/data.json"
fi
cd "$E";shasum -a 256 -c EVIDENCE.sha256
