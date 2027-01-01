#!/bin/bash
set -euo pipefail
a="$(dirname "$0")"
python3.13 -B "$a/verify.py"
for run in cut01 rank02 pivot03 suite04 exchange05 degree06 cover07 side09; do
  echo "Starting $run"
  bash "$a/../$run/replay.sh"
  echo "Verified $run"
done
python3.13 -B -m unittest discover -s research/possibility -v
