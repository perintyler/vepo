#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test801.py"|diff - "$E/tiny.log"
for name in new;do python3.13 -B "$E/binomial801.py" "$name"|diff - "$E/$name.log";done
python3.13 -B "$E/compare801.py"|diff - "$E/compare.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
