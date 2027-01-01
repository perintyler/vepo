#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=f69e747d4b71175e4f781082aefdd6ee54b651e73c3f05229e784a266b0d6baf
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/cached.py" "$@" --all |diff - "$E/cached.json"
    python3.13 -P -B "$E/cached.py" "$@" --all --check "$E/cached.json" |diff - "$E/checked.json"
else
    python3.13 -B research/possibility/atomic_orders.py --all |diff - "$E/cached.json"
    python3.13 -B research/possibility/atomic_orders.py --all --check "$E/cached.json" |diff - "$E/checked.json"
fi
python3.13 -P -B "$E/audit148.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
