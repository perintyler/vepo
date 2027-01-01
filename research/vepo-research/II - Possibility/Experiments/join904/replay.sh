#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"

cd "$E";shasum -a 256 -c EVIDENCE.sha256
