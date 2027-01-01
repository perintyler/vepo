#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=64b4c88e78323e676995e40c4ae9eacb1998afc7c04661ae808335d22894244e
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$f" "$E/${f##*/}"
    test ! -x "$f"
done < "$E/changed.txt"
export PYTHONPATH="$PWD/research/possibility"
python3.13 -B -m unittest discover -s research/possibility -v
d=$(mktemp -d "${TMPDIR%/}/runs28.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    python3.13 -B "$E/../search14/acquire.py" "$d" > "$d/sources.json"
    cmp "$d/sources.json" "$E/../search14/sources.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B examples.py
python3.13 -B rival.py | diff - rival.txt
python3.13 -B -c 'import scans,sys,runpy; sys.modules["floors"]=scans; runpy.run_path("trials.py",run_name="__main__")' "${1:-$d}" | diff - trials.txt
python3.13 -B verify.py "${1:-$d}" | diff - verify.txt
