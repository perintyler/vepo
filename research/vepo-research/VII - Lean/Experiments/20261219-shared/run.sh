#!/bin/bash
set -euo pipefail
dir="$(dirname "$0")"
bash "$dir/replay.sh" History Envelope Probe Observer Shared Meet Tags Cache Joint Controls Transfer
python3.13 -B "$dir/shared.py"
python3.13 -B "$dir/fixture.py"
