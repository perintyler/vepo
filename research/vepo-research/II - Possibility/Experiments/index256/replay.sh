#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path;do
    vepo read 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740 "$path" |cmp - "$path"
    cmp "$E/${path##*/}" "$path"
    test ! -x "$path"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 2 ]];then
    python3.13 -P -B "$E/run256.py" "$@" |diff - "$E/saved.json"
else
    python3.13 -B research/possibility/donor_space.py $(python3.13 -B -c 'import json;x=json.load(open("research/possibility/order_pairs.json"));print(*(s for i in range(240,119,-24)for s in x[str(i)]))') --start 0 --goal 72c92d50aec7b45bc3691d987c9eb55eb5fc3384 |diff - "$E/native.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
