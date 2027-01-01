#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=741f09f6b55e58678d97dc89de4883421407960f1699ef3709d1578fc02e5837
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
if [[ $# == 2 ]];then
    source "$E/env"
    python3.13 -P -B "$E/cached.py" "$1" "$2" |diff - "$E/dictionary_counts.json"
else
    python3.13 -B research/possibility/dictionaries.py |diff - "$E/dictionary_counts.json"
fi
cd "$E";shasum -a 256 -c EVIDENCE.sha256
