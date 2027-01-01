#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=c9ab49c6815d1520402d184f59ef91b68f58f78c2a3af75c8e7a839b2c75d195
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
python3.13 -P -B "$E/frozen.py" |diff - "$E/first.log"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/cached.py" "$@" --all |diff - "$E/cached.json"
    python3.13 -P -B "$E/cached.py" "$@" --all --check "$E/cached.json" |diff - "$E/checked.json"
else
    python3.13 -B research/possibility/optimize_orders.py --all |diff - "$E/cached.json"
    python3.13 -B research/possibility/optimize_orders.py --all --check "$E/cached.json" |diff - "$E/checked.json"
fi
python3.13 -P -B "$E/summary.py" |diff - "$E/summary.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
