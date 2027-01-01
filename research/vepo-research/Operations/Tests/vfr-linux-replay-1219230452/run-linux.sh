#!/bin/bash
set -Eeuo pipefail
run_dir=$(cd "$(dirname "$0")" && pwd)
trap 'status=$?; printf "%s\n" "$status" > "$run_dir/exit.code"' EXIT
cd "$run_dir"
printf 'start=%s\n' "$(date -u +%FT%TZ)"
sudo -n apt-get -qq update
sudo -n apt-get -qq -y -o DPkg::Lock::Timeout=90 install build-essential pkg-config git ripgrep curl python3.13 fuse3 bubblewrap
export RUSTUP_HOME="$run_dir/rustup"
export CARGO_HOME="$run_dir/cargo"
export PATH="$CARGO_HOME/bin:$PATH"
export CARGO_BUILD_JOBS=4
export CARGO_PROFILE_DEV_DEBUG=0
curl --proto '=https' --tlsv1.2 --fail --silent --show-error https://sh.rustup.rs -o rustup-init.sh
sh rustup-init.sh -y --no-modify-path --profile minimal --default-toolchain 1.93.1
rustc --version -v
cargo --version
python3.13 --version
git --version
rg --version
uname -srm
id -u
sha256sum source.pack v5.patch hook.patch archives/*.zip run-both.py run-linux.sh
cat /etc/os-release
revision=2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c
mkdir source bins
git -C source init -q
git -C source index-pack --stdin < source.pack
printf '%s\n' "$revision" > source/.git/shallow
git -C source reset --hard "$revision"
test "$(git -C source rev-parse HEAD)" = "$revision"
test -z "$(git -C source status --porcelain --untracked-files=no)"
test "$(sha256sum v5.patch | cut -d' ' -f1)" = f0a764043a34b2988be143ab4b797d117d5c1a3ed57e0e1b3959b38c943dd7ed
test "$(sha256sum hook.patch | cut -d' ' -f1)" = 5eb1fad362498327c34d01764b94c331a74bb057da8174fbd7555a641e0e5545
export CARGO_TARGET_DIR="$run_dir/target"
build() {
    local stage="$1"
    printf 'build_stage=%s\n' "$stage"
    (cd source && cargo build --locked -p vepo-cli --bin vepo)
    install -m 755 "$CARGO_TARGET_DIR/debug/vepo" "bins/$stage"
    "bins/$stage" --version
    sha256sum "bins/$stage"
}
build pin
git -C source apply --check "$run_dir/v5.patch"
git -C source apply "$run_dir/v5.patch"
git -C source status --porcelain --untracked-files=no
touch source/crates/vepo-cli/build.rs
build v5
git -C source apply --check "$run_dir/hook.patch"
git -C source apply "$run_dir/hook.patch"
git -C source status --porcelain --untracked-files=no
touch source/crates/vepo-cli/build.rs
build hook
python3.13 -B run-both.py --archives archives --output receipts \
    --pin bins/pin --v5 bins/v5 --hook bins/hook --rg "$(command -v rg)"
