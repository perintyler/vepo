#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
d=$(mktemp -d "${TMPDIR%/}/spectrum24.XXXXXXXX")
echo "$d" >&2
shasum -a 256 -c EVIDENCE.sha256
if [[ $# == 0 ]]; then
    python3.13 -B ../search14/acquire.py "$d" > "$d/index.json"
    cmp "$d/index.json" ../search14/sources.json
fi
src=${1:-$d}
python3.13 -B prepare.py "$src" "$d/graph" | diff - prepare.txt
cmp "$d/graph" graph.txt
for x in tails reduced; do clang++ -O2 -std=c++17 -Wall -Wextra "$x.cpp" -o "$d/$x"; done
python3.13 -B validate.py small "$d/tails" | diff - small.txt
"$d/tails" < "$d/graph" > "$d/output" 2> "$d/stats"
cmp "$d/output" kernel.out
diff "$d/stats" kernel.txt
python3.13 -B validate.py "$src" "$d/output" "$d/result" | diff - real.txt
cmp "$d/result" result.csv
python3.13 -B quota.py "$src" | diff - quota.txt
python3.13 -B reduce.py "$src" | diff - jobs.txt
cat graph.txt jobs.txt | "$d/reduced" > "$d/reduced.out" 2> "$d/reduced.stats"
python3.13 -B reduce.py "$src" "$d/reduced.out" >> "$d/reduced.stats"
diff "$d/reduced.stats" reduced.txt
