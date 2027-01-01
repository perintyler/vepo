#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path;do
    vepo read 14a9192bd4b9b8e66b594fd361501911c2830d8faad6620f67e140ff4fc10561 "$path" | cmp - "$path"
    cmp "$E/${path##*/}" "$path"
    test ! -x "$path"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/audit179.py" "$@" audit |diff - "$E/audit.log"
    python3.13 -P -B "$E/audit179.py" "$@" --triple 604 --budget 1024 |diff - "$E/direct.json"
else
    python3.13 -B research/possibility/query_packets.py --triple 604 --budget 1024 |diff - "$E/direct.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
