#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
for i in unix both;do python3.13 -B "$E/world925.py" "$i" |diff - "$E/$i.log";done
python3.13 -B "$E/summary925.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
