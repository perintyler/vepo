#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test770.py" |diff - "$E/tiny.log"
python3.13 -B "$E/greedy770.py" |diff - "$E/greedy.log"
python3.13 -B "$E/scope770.py" |diff - "$E/scope.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
