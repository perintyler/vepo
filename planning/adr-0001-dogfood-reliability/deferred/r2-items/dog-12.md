# dog-12: `vepo open` holds a bulk save until it is confirmed

Milestone A · plan phase 2.1 · was part of dog-06 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The editor poll loop feeds the collector and window. Over the threshold it stops lifting the held set and asks at the terminal; without one it holds.

**Done when**

1. A staggered 3,449-file rewrite during `vepo open` publishes no more than the threshold before holding.
2. `y` at the prompt publishes the held version; `n` keeps holding and the session continues; edits to other files keep saving.
3. With no terminal, the set is held and one line says so.
4. On editor exit the loop drains pending changes once more before deciding; a held set at exit goes to the existing preserve path.
5. A ref advanced by another writer while a set is held is reported; held edits are not overwritten.

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/bulk_save_open.rs`, `changelog.d/dog-12.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/bulk_save_open.rs`, `changelog.d/dog-12.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_open`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary; data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-11

**Stop if.** The poll loop's hash cache makes a held path look unchanged on the next poll. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-12.md`, in this pull request; the milestone's closing item compiles it.
