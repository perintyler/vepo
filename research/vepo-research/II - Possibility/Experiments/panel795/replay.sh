#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test795.py"|diff - "$E/tiny.log"
for name in new old;do python3.13 -B "$E/panel795.py" "$name"|diff - "$E/$name.log";done
python3.13 -B "$E/compare795.py"|diff - "$E/compare.log"
python3.13 -B "$E/extra795.py"|diff - "$E/extra.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
