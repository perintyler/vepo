set -eu
umask 077
export PATH="$(dirname "$(rustup which rustc)"):$PATH"
export HOME="$PWD/h" TMPDIR="$PWD/t" CARGO_HOME="$PWD/c" CARGO_TARGET_DIR="$PWD/target"
export CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
export GIT_CONFIG_NOSYSTEM=1 GIT_AUTHOR_NAME=Test GIT_AUTHOR_EMAIL=test@example.invalid
export GIT_COMMITTER_NAME=Test GIT_COMMITTER_EMAIL=test@example.invalid
mkdir -p "$HOME" "$TMPDIR" "$CARGO_HOME" "$CARGO_TARGET_DIR" logs
