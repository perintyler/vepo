set -eu
r=$PWD
mkdir -p home temp cargo target
tool=$(dirname "$(rustup which cargo)")
cp -cR "$HOME/.cargo/registry" "$r/cargo/"
export HOME="$r/home" TMPDIR="$r/temp" CARGO_HOME="$r/cargo" CARGO_TARGET_DIR="$r/target" PATH="$tool:/usr/bin:/bin:/usr/sbin:/sbin"
export CARGO_PROFILE_DEV_DEBUG=0 CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0
shasum -a 256 -c hashes > verify.txt
wc -l verify.txt
sw_vers
rustc --version
cargo build --offline --locked --manifest-path C/Cargo.toml -p vepo-cli --bin vepo
target/debug/vepo --version
shasum -a 256 target/debug/vepo
