#!/bin/bash
set -euo pipefail
V=$(dirname "$0")
R="$HOME/repos/vepo-research"; C="$R/III - Computation"
T="$1"
id=2a46da84ea807b1faa2080c91fcadfe0c929fff08ee4630be4358228bc90f717
export CARGO_BUILD_JOBS=2 CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0 CARGO_INCREMENTAL=0 CARGO_NET_OFFLINE=true RUST_TEST_THREADS=2
note_job(){
    echo "$(date -u +%FT%TZ) local implication20a $id $2" | tee "$C/Outbox/$(date -u +%Y%m%dT%H%M%SZ)-implication20a-$1.md"
}
capacity(){
    local f="$V/$1-$(date -u +%Y%m%dT%H%M%SZ).json"
    python3.13 -B "$R/Tools/headroom.py" "$PWD" > "$f"
    python3.13 -B -c 'import json,sys;sys.exit(bool(json.load(open(sys.argv[1]))["advisories"]))' "$f"
}
test ! -e "$V/checka.log"; test ! -e "$T/units-impl20a"
test "$(ls "$C/Inbox"|tail -1)" = "$2"
capacity configured
nice -n 15 vepo check "$id" -- syntax:: --test-threads=1 --nocapture > "$V/checka.log" 2>&1 &
pid=$!
note_job start "configured syntax:: started PID $pid. Two Cargo jobs offline."
python3.13 -B "$V/retain.py" "$V/checka.log" "$T/units-impl20a" > "$V/binariesa.sha" &
monitor=$!
rc=0; wait "$pid" || rc=$?
note_job configured "configured PID $pid terminal $rc. Separate fixture pending fresh headroom on success."
wait "$monitor" || echo "copy failed"
python3.13 -B "$V/coverage.py" "$V/checka.log" > "$V/coveragea.json"
tail -13 "$V/coveragea.json"; tail -10 "$V/checka.log"
if test "$rc" != 0 || ! test -x "$T/units-impl20a/vepo_project"; then
    note_job exit "no direct phase. Window returned."
    exit 1
fi
export VEPO_PREVIEW_GOROOT="$(go env GOROOT)"
python3.13 -B "$V/select_inputs.py" "$VEPO_PREVIEW_GOROOT" | diff - "$V/sources.txt"
capacity direct || { note_job postpone "Direct postponed for advisory, no work running."; exit 77; }
nice -n 15 "$T/units-impl20a/vepo_project" --ignored --exact syntax::tests::go_replay::implication::installed_go_proposals --nocapture --test-threads=1 > "$V/installeda.log" 2>&1 &
pid=$!
note_job direct "direct installed inputs started PID $pid."
rc=0; wait "$pid" || rc=$?
note_job exit "sequential fixture PID $pid terminal $rc. Window returned."
python3.13 -B "$V/select_inputs.py" "$VEPO_PREVIEW_GOROOT" | diff - "$V/sources.txt"
tail -4 "$V/installeda.log"; grep -q '1 passed' "$V/installeda.log"
exit "$rc"
