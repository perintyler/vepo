#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
if [[ $# -eq 0 ]];then set -- $(cat "$E/../buffer881/cache");fi
CARGO_BUILD_JOBS=1 python3.13 -B "$E/verify893.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/brief893.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
