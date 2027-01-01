#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path;do
    vepo read 7a1991c2c54fbef6a113eb261f8f2858eac42e3a556f38c801794e0b277641a7 "$path" | cmp - "$path"
    cmp "$E/${path##*/}" "$path"
    test ! -x "$path"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 4 ]];then
    python3.13 -P -B "$E/audit209.py" "$@" |diff - "$E/revised.log"
else
    python3.13 -B research/possibility/prepare_base.py --pair 021 |diff - "$E/native.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
