#!/bin/bash
set -euo pipefail
export PYTHONPATH="$PWD/research/possibility"
id=d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba
for f in alignment.py test_synthesis.py synthesis.py closure.py line_edits.py; do
    vepo read "$id" research/possibility/"$f" | cmp - research/possibility/"$f"
done
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B graphs.py | diff - first.txt
python3.13 -B triangles.py | diff - triangles.txt
