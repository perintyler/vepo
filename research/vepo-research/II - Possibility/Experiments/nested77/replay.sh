#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/nested77.XXXXXXXX")
python3.13 -B "$E/unpack.py" "$d" |diff - "$E/packages"
bash "$E/build.sh" "$d"
mkdir "$d/set"
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
python3.13 -B "$E/../contexts76/stage.py" "$1" "$PWD/research/possibility/dispatch021.json" "$d/set"
cmp "$d/set/keys.json" "$E/../contexts76/keys.json"
printf 'fn demo() { x.y::<u8>(); outer::run(); fn here() { f(); } }\n' > "$d/ok.rs"
printf 'fn oops( {\n' > "$d/bad.rs"
"$d/reader" "$d/set"/{0..281} "$d/ok.rs" "$d/bad.rs" > "$d/nodes" 2> "$d/nodes.err"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
gzip -dc nodes.gz |cmp - "$d/nodes";cmp nodes.err "$d/nodes.err"
python3.13 -B model.py "$d/set" U D M J B |diff - run.txt
for f in U D M J B;do cmp "$f.json" "$d/set/$f.json";done
python3.13 -B verify.py "$d/set" |diff - verify.txt
python3.13 -B pairs.py |diff - pairs.txt
