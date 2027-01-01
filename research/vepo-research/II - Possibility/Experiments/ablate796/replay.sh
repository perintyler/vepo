#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
for name in plain large;do
python3.13 -B "$E/test796.py" "$name"|diff - "$E/$name-tiny.log"
python3.13 -B "$E/ablate796.py" "$name"|diff - "$E/$name.log"
done
python3.13 -B "$E/compare796.py"|diff - "$E/compare.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
