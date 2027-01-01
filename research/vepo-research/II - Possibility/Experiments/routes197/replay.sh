#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path;do
    vepo read 97e3b069673bdb3cd2045442ef50016795a28de8b6257b4f1d8fd4a063d2af3c "$path" | cmp - "$path"
    cmp "$E/${path##*/}" "$path"
    test ! -x "$path"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/audit197.py" "$@" |diff - "$E/stage.log"
else
    python3.13 -B research/possibility/edit_routes.py --pair 402 --start 201326599 --goal 4830040 --histogram |diff - "$E/native.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
