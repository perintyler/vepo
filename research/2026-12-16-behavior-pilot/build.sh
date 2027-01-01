set -eu
mkdir -p adapter
git -C repo archive HEAD | tar xf - -C adapter
mkdir -p adapter/crates/vepo-cli/src/bin
cp view.rs adapter/crates/vepo-cli/src/bin/pilot-view.rs
printf '\n[[bin]]\nname="pilot-view"\npath="src/bin/pilot-view.rs"\n' >> adapter/crates/vepo-cli/Cargo.toml
(cd adapter && cargo build --release --locked --bin pilot-view)
