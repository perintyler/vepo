#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny462.py"|diff - "$E/tiny.log"
python3.13 -B "$E/planes462.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/combine462.py"|diff - "$E/combine.log"
cd "$E"; shasum -a 256 -c EVIDENCE.sha256
shasum -a 256 -c dependencies
