#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/graph213.py" "$@" |diff - "$E/data.log"
python3.13 -B "$E/check213.py" "$@" |diff - "$E/verify.log"
python3.13 -B "$E/tiny213.py" |diff - "$E/tiny.log"
for pair in count213:count strong213:second; do
 python3.13 -B "$E/${pair%:*}.py" |diff - "$E/${pair#*:}.log"
done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
