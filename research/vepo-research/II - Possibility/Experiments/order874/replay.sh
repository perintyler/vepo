#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
(for s in 1 -1;do for d in 0 1 2 3;do
    if [[ $s == 1 && $d == 2 ]];then continue;fi
    python3.13 -B "$E/rerun874.py" "$d" "$s"
done;done) | diff - "$E/panel.log"
python3.13 -B "$E/compare874.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
