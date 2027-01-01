#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test917.py" |diff - "$E/test.log"
for i in 1 2 0; do
 python3.13 -B "$E/pivot917.py" "$i" |diff - "$E/real$i.log"
done
python3.13 -B "$E/brief917.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
