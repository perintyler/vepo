#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=47e5dd96b54a3d92947a6ecb597840dc2498b267b0995fe217a8bc457dec7d5e
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$E/${f##*/}" "$f"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
if [[ $# == 2 ]];then
    source "$E/env"
    python3.13 -P -B "$E/checkcache.py" "$1" "$2" |diff - "$E/synthesis_counts.json"
else
    python3.13 -B research/possibility/pair_synthesis.py --all |diff - "$E/synthesis_counts.json"
fi
cd "$E";shasum -a 256 -c EVIDENCE.sha256
