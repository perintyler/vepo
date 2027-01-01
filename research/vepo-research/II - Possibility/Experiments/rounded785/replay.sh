#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test785.py"|diff - "$E/tiny.log"
for name in double greedy;do python3.13 -B "$E/scope785.py" "$name"|diff - "$E/$name.log";done
python3.13 -B "$E/tally785.py"|diff - "$E/tally.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
