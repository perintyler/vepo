#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d="$(mktemp -d "${TMPDIR%/}/frontier113.XXXXXXXX")"
python3.13 -B "$E/fronts.py" "$d" |diff - "$E/first.log"
python3.13 -B "$E/overlap.py" "$d" |diff - "$E/second.log"
python3.13 -B "$E/oracle.py" |diff - "$E/test.log"
python3.13 -B "$E/selective.py" "$d" |diff - "$E/third.log"
for p in "$E/"*.json;do
    if [[ "${p##*/}" != headroom.json ]];then cmp "$p" "$d/${p##*/}";fi
done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
