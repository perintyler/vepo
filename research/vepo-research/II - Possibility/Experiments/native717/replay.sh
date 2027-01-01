#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_source_effects.py
python3.13 -B research/possibility/source_effects.py --protect 3 --conflicts --compare |diff - "$E/native.log"
python3.13 -B research/possibility/source_effects.py --protect 3 --protect 4 --compare --conflicts |diff - "$E/blocked.log"
python3.13 -B research/possibility/source_effects.py --unit --price 0 --rank 105553116266495 --compare |diff - "$E/high.log"
python3.13 -B - "$E" <<'PY'
from pathlib import Path
import sys,json
E=Path(sys.argv[1])
a,b,c,d=[json.loads((E/(n+".log")).read_text()) for n in ("stage","blocked","high","../native712/native")]
assert a["minimal_by_size"]=={"2":52,"3":4} and len(a["active_ids"])==112 and a["compared_effects"]
assert a["status"]=="optimal" and 3 not in a["xor"]
assert b["status"]=="infeasible" and b["conflict"]==[3,4]
assert all(c[k]==d[k] for k in ("cost","rank","xor","frontier","actual","possible_rank"))
print("high",c["witness"],c["audit"]==d["audit"])
print("sample",a["pricing"],a["direct"],a["audit"])
PY
cd "$E";shasum -a 256 -c EVIDENCE.sha256
