#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=d6a0cd113686d9f0a8a4b80917106d342a9be59805e291381198358e61a93241
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
if [[ $# == 2 ]];then
    source "$E/env"
    python3.13 -P -B "$E/cached.py" "$1" "$2" |diff - "$E/migration_plans.json"
else
    python3.13 -B research/possibility/migration.py --all |diff - "$E/migration_plans.json"
fi
cd "$E";shasum -a 256 -c EVIDENCE.sha256
