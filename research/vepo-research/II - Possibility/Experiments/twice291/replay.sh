#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
T=$(mktemp -d "${TMPDIR:-/tmp}/vepo-twice291.XXXXXXXX")
python3.13 -B "$E/tiny291.py" |diff - "$E/tiny.log"
python3.13 -B "$E/twice291.py" "$1" "$T" |diff - "$E/main.log"
for f in 21.smt2 37.smt2 37.json;do cmp "$T/$f" "$E/$f";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
