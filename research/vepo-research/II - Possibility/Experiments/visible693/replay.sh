#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$E/${f##*/}" "$f";done < "$E/changed.txt"
cmp "$E/lift_example.json" research/possibility/lift_example.json
python3.13 -B -m unittest discover -s research/possibility -p test_source_images.py
python3.13 -B research/possibility/source_images.py --compare --audit-all |diff - "$E/native.log"
python3.13 -B research/possibility/source_images.py --model "$E/miss.json" |diff - "$E/miss.log"
source "$E/env"
scratch=$(mktemp -d)
python3.13 -B "$E/gen693.py" 2>"$scratch/gen.err" |diff - "$E/image_proof.json"
diff "$scratch/gen.err" "$E/gen.err"
python3.13 -B "$E/stage693.py"|diff - "$E/early.log"
python3.13 -B "$E/cases693.py"|diff - "$E/earlycases.log"
python3.13 -B "$E/tamper693.py" |diff - "$E/tamper.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
