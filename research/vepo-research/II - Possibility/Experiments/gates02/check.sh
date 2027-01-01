#!/bin/bash
set -euo pipefail
dir="$(dirname "$0")"
for i in {1..40}; do
  python3.13 -B "$HOME/repos/vepo-research/Tools/headroom.py" "$PWD" > "$dir/host-$i.json"
  if python3.13 -B -c 'import json,sys; j=json.load(open(sys.argv[1])); sys.exit(bool(j["advisories"] or j["unavailable"]))' "$dir/host-$i.json"; then
    export CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1
    for id in b24870847a048fcb95fd0b3ae4581b6907d37e362991baccae028b8c090194f5 c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae; do
      rc=0
      vepo check "$id" > "$dir/$id.log" 2>&1 || rc=$?
      echo "$id $rc" | tee -a "$dir/status"
      tail -10 "$dir/$id.log"
      if [ "$id" = "b24870847a048fcb95fd0b3ae4581b6907d37e362991baccae028b8c090194f5" ]; then
        python3.13 -B "$HOME/repos/vepo-research/Tools/headroom.py" "$PWD" > "$dir/after-$i.json"
        python3.13 -B -c 'import json,sys; sys.exit(bool(json.load(open(sys.argv[1]))["advisories"]))' "$dir/after-$i.json" || exit 3
      fi
    done
    exit 0
  fi
  sleep 15
done
exit 2
