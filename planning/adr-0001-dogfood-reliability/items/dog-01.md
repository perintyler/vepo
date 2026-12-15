# dog-01: Every vepo binary carries a full build identity and prints a short one

Milestone A · plan phase 1 · was part of dog-01 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A `BuildId` (version, full 40-character sha or `unknown`, `clean|dirty|unknown`) is defined in `vepo-core`, filled by `vepo-cli`'s `build.rs`, and printed by `vepo --version`. It lives in `vepo-core` so the event recorder, the lease daemon and MCP can all carry it (review finding 9).

**Done when**

1. `vepo --version` on a clean checkout prints `vepo 0.1.0 (<first 7 of sha>, clean)`; `vepo --version --full` prints the 40-character sha. The displayed 7 characters are a prefix of the full id, never a separate `--short` lookup.
2. A build after editing a tracked file outside `crates/vepo-cli` prints `dirty`; reverting and rebuilding prints `clean` again; a new commit with no source change changes the sha.
3. A build inside a linked Git worktree reports that worktree's HEAD.
4. With no Git metadata it compiles and prints `(unknown, unknown)`.
5. `VEPO_BUILD_SHA` and `VEPO_BUILD_DIRTY` override detection only when they parse: 40 hex characters, and `clean` or `dirty`. Anything else (a path, a longer string) becomes `unknown`.
6. `BuildId` is `Copy`, has no `String` field, and the binary sets it once at start (`vepo_core::build::set`); a second `set` is ignored.

**Files.**
- May touch: `crates/vepo-cli/build.rs`, `crates/vepo-cli/Cargo.toml`, `crates/vepo-cli/src/build_info.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-core/src/build.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-cli/tests/build_identity.rs`, `changelog.d/dog-01.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/build.rs`, `crates/vepo-cli/src/build_info.rs`, `crates/vepo-core/src/build.rs`, `crates/vepo-cli/tests/build_identity.rs`, `changelog.d/dog-01.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 150, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test build_identity`; `cargo test -p vepo-core build`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Becomes the installer's trust check (dog-25). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** nothing

**Stop if.** `build.rs` needs a new dependency. Detection makes a no-change incremental build rebuild the crate. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-01.md`, in this pull request; the milestone's closing item compiles it.
