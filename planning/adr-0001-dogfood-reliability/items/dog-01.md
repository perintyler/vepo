# dog-01: Every vepo binary carries a build identity and prints a short one

Identity · r2 dog-01 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A `BuildId` (version, 40-character sha or `unknown`, `clean`, `dirty` or `unknown`) defined in `vepo-core`, filled by `vepo-cli`'s `build.rs`, printed by `vepo --version`. Every event carries it; without it no number can be tied to a build.

**Done when**

1. `vepo --version` on a clean checkout prints `vepo 0.1.0 (<first 7 of sha>, clean)`; `--version --full` prints 40 characters. The 7 are a prefix of the 40.
2. Editing a tracked file outside `crates/vepo-cli` and rebuilding prints `dirty`; reverting prints `clean`; a new commit with no source change changes the sha; a linked worktree reports its own HEAD.
3. No Git metadata and no overrides (a source tarball): compiles and prints `(unknown, unknown)`.
4. `VEPO_BUILD_SHA` and `VEPO_BUILD_DIRTY` are each optional. A present, well-formed value (40 lowercase hex; `clean` or `dirty`) replaces detection for that field. A present, malformed value makes that field `unknown`; it never falls back to detection and is never stored as given. One test per field for absent, valid and malformed.
5. `BuildId` is `Copy` with no heap field. `vepo_core::build::set` is called once by the binary; a second call is ignored. Library code reads `build::get()`, which is `unknown` if never set.
6. A no-change incremental `cargo build` does not rebuild `vepo-cli` (the build script's rerun conditions are exact).

**Files.**
- May touch: `crates/vepo-cli/build.rs`, `crates/vepo-cli/Cargo.toml`, `crates/vepo-cli/src/build_info.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-core/src/build.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-cli/tests/build_identity.rs`, `changelog.d/dog-01.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/build.rs`, `crates/vepo-cli/src/build_info.rs`, `crates/vepo-core/src/build.rs`, `crates/vepo-cli/tests/build_identity.rs`, `changelog.d/dog-01.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 245, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test build_identity`; `cargo test -p vepo-core build`. Mac run before merge: `cargo build --release && target/release/vepo --version --full` in a clean checkout and in a linked worktree.

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** nothing

**Stop if.** `build.rs` needs a dependency. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-01.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
