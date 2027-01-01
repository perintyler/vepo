#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/structure788.py"|diff - "$E/look.log"
python3.13 -B "$E/trace788.py"|diff - "$E/trace.log"
for name in double greedy;do python3.13 -B "$E/mate788.py" "$name"|diff - "$E/$name.log";done
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
