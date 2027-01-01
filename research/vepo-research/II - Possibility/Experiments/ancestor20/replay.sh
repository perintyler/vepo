#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
d=$(mktemp -d "${TMPDIR%/}/ancestor20.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    python3.13 -B ../search14/acquire.py "$d" > "$d/sources.json"
    cmp "$d/sources.json" ../search14/sources.json
fi
src=${1:-$d}
clang++ -O2 -std=c++17 matrix.cpp -o "$d/matrix"
python3.13 -B tiny.py "$d/matrix" | diff - tiny.txt
python3.13 -B equivalence.py "$src" | diff - equivalence.txt
python3.13 -B packed.py "$src" cone | diff - cone.txt
python3.13 -B produce.py "$src" "$d/input" "$d/meta" | diff - produce.txt
"$d/matrix" < "$d/input" > "$d/answer" 2> "$d/matrix.txt"
diff "$d/matrix.txt" matrix.txt
python3.13 -B unpruned.py "$src" "$d/input2" "$d/meta2" | diff - unpruned.txt
python3.13 -B finish.py "$src" "$d" | diff - finish.txt
cmp "$d/pairs.csv" pairs.csv
python3.13 -B supports.py "$d" | diff - supports.txt
