#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
(cd "$E";shasum -a 256 -c EVIDENCE.sha256)
d=$(mktemp -d "${TMPDIR%/}/binary74.XXXXXXXX")
mkdir "$d/work" "$d/feedback73"
cp "$E/../feedback73/three.json" "$d/feedback73/"
cmp "$E/offers.json" "$E/../robust71/offers.json"
cp "$E"/*.py "$E/offers.json" "$d/work"
cd "$d/work"
for s in attack cover view actual upgrade focus full verify tiny;do
    python3.13 -B "$s.py" > "$s.txt"
    f="$s"
    if [[ "$s" == attack ]];then f=test;fi
    diff "$s.txt" "$E/$f.txt"
done
for s in cover b policy;do cmp "$s.json" "$E/$s.json";done
