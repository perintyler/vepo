#!/bin/bash
set -euo pipefail
L="$HOME/repos/vepo-research/VII - Lean"
P="${PROOF_ROOT:-$L/Proofs}"
D=$(mktemp -d "${TMPDIR:-/tmp}/lean-history.XXXXXXXX")
trap 'rm -rf "$D"' EXIT
export LEAN_PATH="$D"
"$L/lean" --version
if [ "$#" -eq 0 ]; then set -- History Envelope Probe Observer Columns Tie; fi
for unit in "$@"; do
  "$L/lean" -R "$P" -o "$D/$unit.olean" "$P/$unit.lean"
done
