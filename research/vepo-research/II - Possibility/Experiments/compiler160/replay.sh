#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do
    vepo read 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/cached.py" "$@" --all |diff - "$E/compiled.json"
    python3.13 -P -B "$E/cached.py" "$@" --all --check "$E/compiled.json" --mix 1 2 3 |diff - "$E/checked.json"
else
    python3.13 -B research/possibility/workload_orders.py --all |diff - "$E/compiled.json"
    python3.13 -B research/possibility/workload_orders.py --all --check "$E/compiled.json" --mix 1 2 3 |diff - "$E/checked.json"
fi
python3.13 -P -B "$E/audit160.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
