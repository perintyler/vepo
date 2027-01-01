#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d="$(mktemp -d "${TMPDIR%/}/peel119.XXXXXXXX")"
if [[ $# == 1 ]];then
    python3.13 -B "$E/graphs.py" "$1" "$d"|diff - "$E/graphs.log"
    for p in "$E/"[0-9][0-9][0-9].json;do cmp "$p" "$d/${p##*/}";done
fi
python3.13 -B "$E/peel.py" |diff - "$E/first.log"
python3.13 -B "$E/diagnose.py"|diff - "$E/second.log"
python3.13 -B "$E/certify.py" "$d"|diff - "$E/third.log"
for p in "$E/"*plan.json;do cmp "$p" "$d/${p##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
