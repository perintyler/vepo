#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B tiny.py | diff - tiny.txt
python3.13 -B public.py | diff - public.txt
