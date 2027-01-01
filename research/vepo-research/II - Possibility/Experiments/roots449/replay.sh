#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny449.py" |diff - "$E/tiny.log"
python3.13 -B "$E/diag449.py" "$@" | diff - "$E/diag.log"
grep -Ev '^(before|after)' "$E/diag.log" |diff - "$E/select.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
