set -euxo pipefail
test "$(hostname -s)" = "vepo-w06-261217-2326-26zw-$1"
umask 077
mkdir "$HOME/evidence"
date -u
sudo apt-get -qq update
sudo env DEBIAN_FRONTEND=noninteractive apt-get -qq install -y --no-install-recommends git build-essential pkg-config libssl-dev curl fuse3 libfuse3-dev bubblewrap python3 perl ca-certificates
curl -fsSL --retry 3 https://sh.rustup.rs -o rustup.sh
sh rustup.sh -y --profile minimal --default-toolchain 1.100.1
source "$HOME/.cargo/env"
rustc -Vv; cargo --version; uname -a; cat /etc/os-release; ldd --version; git --version; python3 --version; python3 -c 'import sqlite3; print(sqlite3.sqlite_version)'; bwrap --version; fusermount3 --version; ls -l /dev/fuse || true
id; test "$(id -u)" -ne 0; unshare -Ur true
if [ "$1" = no ]; then
  if test -c /dev/fuse; then sudo rm /dev/fuse; fi
  test ! -e /dev/fuse
else
  test -c /dev/fuse
fi
date -u
cd "$HOME/repo"
export PATCH="$HOME/wave.patch" MANIFEST="$HOME/bundle-wave.json"
git rev-parse HEAD; git status --porcelain; sha256sum "$PATCH" "$MANIFEST"
echo "63e0f6f95df02ec57c28ccd16479a665dec5649832e53ef508f8388a02fd4ff1  $PATCH" | sha256sum -c -
python3 -IB -c 'import json;assert json.load(open("../bundle-wave.json"))["id"]=="6ca7603302d148896e26f72b40522095d4de8498433a23609d9029c1767e407c"'
set -euo pipefail
test "$(git rev-parse HEAD)" = 7734cbc3a323010a68550c624e07a0f270a4056c
test -z "$(git status --porcelain)"
python3 -IB - "$PATCH" "$MANIFEST" <<'PY'
import hashlib,json,pathlib,sys
patch,manifest=map(pathlib.Path,sys.argv[1:])
assert hashlib.sha256(patch.read_bytes()).hexdigest()==json.loads(manifest.read_text())["sha256"]
PY
git apply --check "$PATCH"
git apply "$PATCH"
git apply --reverse --check "$PATCH"
git status --porcelain >../evidence/before
git ls-files --cached --others --exclude-standard -z | xargs -0 sha256sum >../evidence/hashes
