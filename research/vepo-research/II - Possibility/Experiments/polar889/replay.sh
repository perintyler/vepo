#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/inspect889.py"|diff - "$E/inspect.log"
(for key in 48 16; do for tag in pure core block seam; do
    python3.13 -B "$E/polar889.py" "$tag" "$key"
done;done)|diff - "$E/main.log"
python3.13 -B "$E/summary889.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
