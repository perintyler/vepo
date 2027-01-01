#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=cdfa4edd1ee8c94cce8c69b2a26990f98805c1b24fa6a9b64a47c9fa0f59a55d
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
if [[ $# == 2 ]];then
    source "$E/env"
    python3.13 -P -B "$E/cached.py" "$1" "$2" --all |diff - "$E/live.json"
else
    python3.13 -B research/possibility/sample_orders.py --all |diff - "$E/live.json"
fi
cd "$E";shasum -a 256 -c EVIDENCE.sha256
