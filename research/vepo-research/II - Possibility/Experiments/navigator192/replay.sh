#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path;do
    vepo read 84164683a81bf8949dbe86906bcc79f8847ffde3902f2503857c3e8babb4ccfd "$path" | cmp - "$path"
    cmp "$E/${path##*/}" "$path"
    test ! -x "$path"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/audit192.py" "$@" |diff - "$E/audit.log"
else
    python3.13 -B research/possibility/state_navigator.py --pair 021 --names fixture --actions +5 -5 +55 -55 +3 -1 |diff - "$E/native.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
