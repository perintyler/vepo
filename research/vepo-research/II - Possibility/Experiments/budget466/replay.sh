#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/duplicate466.py"|diff - "$E/duplicate.log"
python3.13 -B "$E/check466.py"|diff - "$E/tiny.log"
python3.13 -B "$E/repeat466.py" "$@"|diff - "$E/repeat.log"
cd "$E"; shasum -a 256 -c EVIDENCE.sha256
