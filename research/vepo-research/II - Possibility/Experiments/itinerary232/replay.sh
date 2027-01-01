#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path;do
    vepo read 042d04a3a9b2788831208baf05e3172d7bb56e9d72c75fef9937196e5dae1991 "$path" |cmp - "$path"
    cmp "$E/${path##*/}" "$path"
    test ! -x "$path"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/audit232.py" "$@" |diff - "$E/saved.log"
else
    python3.13 -B research/possibility/itinerary.py 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543 d6a66552d3a40af452bba197cec284890bd8ccb9 --fee 10 --batch ino --batch build_slot_env --batch cmd_lease_start --batch build_commit_message lease_debug_op |diff - "$E/native.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
