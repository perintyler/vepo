#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=5259ab43cbabd393fcb8037434956961109f518c4e2f6922202ac5fd3cb3ecd9
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
python3.13 -P -B "$E/frozen.py" |diff - "$E/first.log"
if [[ $# == 2 ]];then
    python3.13 -P -B "$E/cached.py" "$1" "$2" --all |diff - "$E/live.json"
    python3.13 -P -B "$E/cached.py" "$1" "$2" --all --check "$E/live.json" |diff - "$E/checked.json"
else
    python3.13 -B research/possibility/cumulative.py --all |diff - "$E/live.json"
    python3.13 -B research/possibility/cumulative.py --all --check "$E/live.json" |diff - "$E/checked.json"
fi
cd "$E";shasum -a 256 -c EVIDENCE.sha256
