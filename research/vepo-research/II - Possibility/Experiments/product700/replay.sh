#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$E/${f##*/}" "$f";done < "$E/changed.txt"
cmp "$E/lift_example.json" research/possibility/lift_example.json
python3.13 -B -m unittest discover -s research/possibility -p test_source_product.py
python3.13 -B research/possibility/source_product.py --compare --passive 2085924839766513752338888384931203236916703635113918720651407820138886450957656787131798913023 |diff - "$E/native.log"
cmp "$E/image_proof.json" research/possibility/image_proof.json
source "$E/env"
python3.13 -B "$E/gen700.py"|diff - "$E/repair_product.json"
python3.13 -B "$E/probe700.py"|diff - "$E/probe.log"
python3.13 -B "$E/trial700.py"|diff - "$E/trial.log"
python3.13 -B "$E/break700.py"|diff - "$E/negative.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
