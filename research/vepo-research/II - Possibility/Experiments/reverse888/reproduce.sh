#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
(for key in 48 16; do for tag in degree reverse centroid; do
    python3.13 -B "$E/fixed888.py" "$tag" "$key"
done;done)|diff - "$E/main.log"
python3.13 -B "$E/summary888.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
