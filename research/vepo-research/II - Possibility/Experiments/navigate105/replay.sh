#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=69ecd2b1b324aaa681e0ab85b71843987b09b85fa6fd8285f4407db5ad69f750
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
if [[ $# == 2 ]];then
    source "$E/env"
    python3.13 -P -B "$E/cached.py" "$1" "$2" |diff - "$E/routing_counts.json"
else
    python3.13 -B research/possibility/route_dictionary.py --verify-all |diff - "$E/routing_counts.json"
fi
cd "$E";shasum -a 256 -c EVIDENCE.sha256
