#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny467.py"|diff - "$E/tiny.log"
python3.13 -B "$E/tree467.py" "$@"|diff - "$E/tree.log"
python3.13 -B "$E/native467.py" "$@"|diff - "$E/main.log"
cd "$E"; shasum -a 256 -c EVIDENCE.sha256;shasum -a 256 -c dependencies
