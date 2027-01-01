set -eu
S=$1
D=$(dirname "$(dirname "$0")")
# Minimal fixture from the one-file Vepo root, no branch or history mutation.
oid=6e7706bc43c27200ed0b28f182b3e361439aa524
{ printf '# v2 git bundle\n%s refs/heads/main\n\n' "$oid"
  printf '%s\n' "$oid" | git pack-objects --stdout --revs
} > "$S/fixture.bundle"
git bundle verify "$S/fixture.bundle"
export COPYFILE_DISABLE=1
python3 - "$S" <<'PY'
import sys,hashlib,tarfile
from pathlib import Path
s=Path(sys.argv[1])
files=['Cargo.lock','Cargo.toml','scripts/vepo-codex']+[str(p.relative_to(s/'C')) for p in sorted((s/'C/crates').rglob('*')) if p.is_file() and ('src' in p.parts or p.name in ('Cargo.toml','build.rs'))]
with (s/'hashes').open('w') as h,tarfile.open(s/'payload.tgz','w:gz') as t:
    for f in files:
        x=s/'C'/f
        t.add(x,'C/'+f)
        print(hashlib.sha256(x.read_bytes()).hexdigest(),' C/'+f,file=h)
    t.add(s/'fixture.bundle','fixture.bundle')
PY
