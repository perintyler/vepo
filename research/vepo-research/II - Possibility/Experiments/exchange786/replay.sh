#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test786.py"|diff - "$E/tiny.log"
for name in double greedy;do python3.13 -B "$E/scope786.py" "$name" 8|diff - "$E/$name.log";done
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
