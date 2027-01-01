#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
if [[ $# -eq 0 ]];then set -- $(cat "$E/cache");fi
CARGO_BUILD_JOBS=1 python3.13 -B "$E/buffer881.py" "$@" |diff - "$E/data.log"
(for key in 80 64 48 32 24 16 8;do
    for kind in table symbolic; do
        python3.13 -B "$E/solve881.py" "$kind" "$key"
    done
done)|diff - "$E/main.log"
python3.13 -B "$E/brief881.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
