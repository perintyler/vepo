#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path;do
    vepo read bc7436e771d256d67015a51da45b879bfe2c590201d5925041f8279b4ca0e2fd "$path" |cmp - "$path"
    cmp "$E/${path##*/}" "$path"
    test ! -x "$path"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/audit218.py" "$@" |diff - "$E/saved.log"
else
    python3.13 -B research/possibility/overlay_menu.py 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543 d6a66552d3a40af452bba197cec284890bd8ccb9 --root build_commit_message --root lease_debug_op |diff - "$E/native.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
