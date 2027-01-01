set -euo pipefail
umask 077
root="$HOME/.cache/vepo-research"
results="$root/2026-12-17-wave06-live-results"
src="$root/dogfood/wave-06-live.noindex/vepo-w06"
base=7734cbc3a323010a68550c624e07a0f270a4056c
lab=$(mktemp -d "$root/w06-review.XXXXXXXX")
echo "$lab"
export PATCH="$results/evidence/wave.patch"
export MANIFEST="$results/evidence/bundle-wave.json"
(cd "$results" && shasum -a 256 -c SHA256SUMS >/dev/null)
test "$(git -C "$src" rev-parse HEAD)" = "$base"
git clone -q --no-local --no-tags --single-branch --depth 1 \
  -b vepo/codex-url-261217-1045 "$src" "$lab/repo"
git -C "$lab/repo" remote remove origin
git -C "$lab/repo" checkout -q --detach "$base"
python3 -IB "$results/audit.py" "$lab/repo"
git -C "$lab/repo" apply --check "$PATCH"
git -C "$lab/repo" apply --numstat "$PATCH"
python3 -IB - "$PATCH" "$MANIFEST" <<'PY'
import hashlib,json,sys
from pathlib import Path
p,m=map(Path,sys.argv[1:])
b=json.loads(m.read_bytes())
assert b['id']=='6ca7603302d148896e26f72b40522095d4de8498433a23609d9029c1767e407c'
assert hashlib.sha256(p.read_bytes()).hexdigest()==b['sha256']=='63e0f6f95df02ec57c28ccd16479a665dec5649832e53ef508f8388a02fd4ff1'
PY
git -C "$lab/repo" apply "$PATCH"
git -C "$lab/repo" apply --reverse --check "$PATCH"
git -C "$lab/repo" rev-parse HEAD; shasum -a 256 "$PATCH"; git -C "$lab/repo" status --short
