#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path; do
    vepo read 7901cb36f90c53497398e3d771458dbcb5a50b00742189e90d4fd4643de67893 "$path" | cmp - "$path"
    cmp "$E/${path##*/}" "$path"
    test ! -x "$path"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
if [[ $# == 3 ]]; then
    python3.13 -P -B "$E/historical277.py" "$@" |diff - "$E/saved.log"
else
    python3.13 -B research/possibility/transaction_spectrum.py e371de696f7ce6f6927ec1a621e1a8b122cb8d60 3f20d28a4a8b829750d5033151e9938a0c104cf4 9a3ee0a2bf2583bf73b69d016c9b511887500374 119c87394e40c3b538829d2c8eb08e581f790103 72c92d50aec7b45bc3691d987c9eb55eb5fc3384 b640cd66f47d1e8fa3b18285cccfa59349d8a49f |diff - "$E/native.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
