# dog-02: A shared test harness reproduces the incident and drives every save path

Milestone A · plan phase 2 · new in revision 2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Test-only. A helper module that builds a repository with 3,449 tracked files, rewrites them all at once or staggered over time, and starts each save path (run, leased run, lease autosave, open, mount). ork asks for this harness in wave 1 so later items test the real shape (review, waves).

**Done when**

1. `common::bulk::repo(n)` builds an initialized vepo repository with `n` tracked files in a temp dir with its own `HOME`, data directory and Slot pool.
2. `rewrite_all()` and `rewrite_staggered(batch, gap)` change every file; `delete(n)` removes n files.
3. `common::store_fixture()` returns a repository whose store and Deltas were written by `main` at `e0d2e0c` (checked-in tarball), for compatibility tests.
4. A self-test proves that on `main` today the 3,449-file rewrite **does** enter a Delta through `vepo run` (the assertion later items invert).
5. Nothing here touches the real home: the self-test fails if `$HOME` of the test process is read.

**Files.**
- May touch: `crates/vepo-cli/tests/common/mod.rs`, `crates/vepo-cli/tests/common/bulk.rs`, `crates/vepo-cli/tests/harness_selftest.rs`, `crates/vepo-cli/tests/fixtures/store_e0d2e0c.tar.gz`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`, `crates/*/src/**`, `scripts/**`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/common/mod.rs`, `crates/vepo-cli/tests/common/bulk.rs`, `crates/vepo-cli/tests/harness_selftest.rs`, `crates/vepo-cli/tests/fixtures/store_e0d2e0c.tar.gz`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (tests only).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test harness_selftest`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** nothing

**Stop if.** A 3,449-file fixture makes the suite more than about 20 s slower on the hosted runner (then use it once and a 200-file variant elsewhere). Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).
