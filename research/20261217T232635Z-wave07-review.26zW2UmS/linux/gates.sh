set -euxo pipefail
source "$HOME/.cargo/env"
cd "$HOME/repo"
export PATCH="$HOME/wave.patch" MANIFEST="$HOME/bundle-wave.json"
git apply --reverse --check "$PATCH"
test "$(id -u)" -ne 0
date -u
if test "$1" = no; then
  test ! -e /dev/fuse
  log=$(mktemp)
  echo "$log"
  VEPO_TEST_NO_FUSE=1 cargo test --locked -p vepo-cli --test virtual_source_refusal virtual_source_requires_fuse -- --nocapture 2>&1 | tee "$log"
  echo "negative rc=$?"
  test ! -e /dev/fuse
else
  logs=$(mktemp -d)
  echo "$logs"
  echo "$logs" >../evidence/path
  set +e
  cargo test --locked --workspace virtual_source -- --nocapture 2>&1 | tee "$logs/routing.log"
  echo "rc=$?"
  date -u
  cargo test --locked -p vepo-cli --test virtual_source -- --ignored --nocapture 2>&1 | tee "$logs/source.log"
  echo "rc=$?"
  date -u
  cargo test --locked -p vepo-cli --test virtual_source_live -- --ignored --nocapture 2>&1 | tee "$logs/live.log"
  echo "rc=$?"
  date -u
  cargo build --locked --bin vepo
  echo "rc=$?"
  date -u
  export VEPO_PNPM_TOOLS="$logs/tools"
  echo "rc=$?"
  date -u
  bash scripts/virtual-pnpm/install-tools.sh "$VEPO_PNPM_TOOLS" 2>&1 | tee "$logs/tools.log"
  echo "rc=$?"
  date -u
  python3 -IB scripts/virtual-pnpm/check.py "$PWD/target/debug/vepo" 2>&1 | tee "$logs/frozen.log"
  echo "rc=$?"
  date -u
  python3 -IB scripts/virtual-pnpm/live.py "$PWD/target/debug/vepo" 2>&1 | tee "$logs/packages.log"
  echo "rc=$?"
  date -u
  "$VEPO_PNPM_TOOLS/node" --version
  "$VEPO_PNPM_TOOLS/pnpm" --version
  sha256sum "$VEPO_PNPM_TOOLS/node" "$VEPO_PNPM_TOOLS/pnpm"
fi
sha256sum target/debug/vepo
date -u
