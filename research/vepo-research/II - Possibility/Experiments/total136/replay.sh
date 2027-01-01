#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/complete.py" |diff - "$E/first.log"
# The direct graph pass is expected to stop at the 021 visit guard.
python3.13 -B - "$E" <<'SCRIPT'
import subprocess,sys,pathlib
e=pathlib.Path(sys.argv[1])
p=subprocess.run([sys.executable,"-B",str(e/"oracle_total.py")],capture_output=True)
assert p.returncode==1 and p.stderr.endswith(b"OverflowError: edge budget\n")
assert p.stdout==(e/"second.log").read_bytes()
SCRIPT
python3.13 -B "$E/sampled.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
