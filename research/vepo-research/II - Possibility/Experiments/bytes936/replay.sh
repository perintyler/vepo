#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
if [[ $# -eq 0 ]];then set -- $(cat "$E/../buffer881/cache");fi
export CARGO_BUILD_JOBS=1
python3.13 -B "$E/bytes936.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/summary936.py" |diff - "$E/brief.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
