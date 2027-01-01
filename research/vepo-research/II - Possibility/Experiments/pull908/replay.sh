#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test908.py"|diff - "$E/test.log"
(for key in 8 16;do python3.13 -B "$E/pull908.py" "$key";done)|diff - "$E/main.log"
python3.13 -B "$E/brief908.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
