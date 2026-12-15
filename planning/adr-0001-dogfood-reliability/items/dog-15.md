# dog-15: The store can create a named Delta only if the name is free

Milestone A · plan phase 2.2 · was part of dog-09 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `create_ref_if_absent` in one transaction. Today named creation goes through an upsert, so a restore that checks first and writes second can overwrite a Delta created in between (finding 6).

**Done when**

1. Creating a ref that exists returns `AlreadyExists` and changes nothing, including the op log.
2. Two processes creating the same name at once: exactly one succeeds.
3. Existing callers of the upsert path behave as before (store tests unchanged).

**Files.**
- May touch: `crates/vepo-core/src/store.rs`, `changelog.d/dog-15.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `changelog.d/dog-15.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 80, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core store`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Store write path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-03

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-15.md`, in this pull request; the milestone's closing item compiles it.
