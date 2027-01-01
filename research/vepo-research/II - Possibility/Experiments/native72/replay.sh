#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
(cd "$E";shasum -a 256 -c EVIDENCE.sha256)
source "$E/env"
id=c1dff2d2e8fff2906207ff5931267aff267d4ae758e6f51f4ef22c329e71f055
manifest="$PWD/research/possibility/acquisition021.json"
for f in catalog.py line_edits.py products.py acquisition021.json;do
    vepo read "$id" research/possibility/"$f" | cmp - research/possibility/"$f"
done
d=$(mktemp -d "${TMPDIR%/}/native72.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
python3.13 -B "$E/decode.py" "$1" "$manifest" "$d" | diff - "$E/decode.txt"
for f in keys charges;do cmp "$d/$f.json" "$E/$f.json";done
python3.13 -B "$E/native.py" "$d" "$d"
for f in files labels;do cmp "$d/$f.json" "$E/$f.json";done
if python3.13 -B "$E/recover.py" "$1" "$manifest" "$d" > "$d/status" 2>"$d/error";then exit 1;fi
grep 'OverflowError: retained' "$d/error"
diff "$d/status" "$E/recover.txt"
python3.13 -B "$E/retry.py" "$1" "$manifest" "$d" | diff - "$E/retry.txt"
