#!/bin/bash
set -euo pipefail
e="$(dirname "$0")"
log=$(mktemp "$TMPDIR/possibility-log.XXXXXXXX")
python3.13 -B "$e/fixture.py" > "$log"
python3.13 -B "$e/oracle.py" "$log" | cmp - "$e/oracle.log"
echo "fresh receipts $log"
