# dog-01: Every vepo binary reports the commit it was built from and whether the tree was dirty

Milestone A · plan phase 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `vepo --version` prints `vepo <version> (<short sha>, clean|dirty)`, taken at build time by a `build.rs`. Without this, no later measurement can be tied to a build.

**Done when**

1. `vepo --version` on a build from a clean checkout prints `vepo 0.1.0 (<7-char sha>, clean)`; the sha equals `git rev-parse --short=7 HEAD`.
2. A build with an uncommitted change to a tracked file prints `dirty`.
3. A build with no Git metadata (source tarball) compiles and prints `(unknown, unknown)`.
4. `VEPO_BUILD_SHA` and `VEPO_BUILD_DIRTY` set at build time override detection (the installer builds from an exported tree).
5. The same sha and dirty state are available to Rust code as constants (`build_info::SHA`, `build_info::DIRTY`) for the event recorder.

**Files.**
- May touch: `crates/vepo-cli/build.rs`, `crates/vepo-cli/Cargo.toml`, `crates/vepo-cli/src/build_info.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/build_identity.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/build.rs, crates/vepo-cli/src/build_info.rs, crates/vepo-cli/tests/build_identity.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test build_identity`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** nothing

**Stop if.** `build.rs` needs a new dependency (then `Cargo.lock` changes: stop and widen the item). Re-running detection makes an incremental build noticeably slower.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
