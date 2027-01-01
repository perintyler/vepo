#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/attachment_check.py |diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -v
if [ "$#" -gt 0 ];then
  source "$E/env"
  python3.13 -B "$E/native316.py" "$1" |diff - "$E/root.log"
  python3.13 -B "$E/cached316.py" "$1" |diff - "$E/cache.log"
fi
cd "$E";shasum -a 256 -c EVIDENCE.sha256
