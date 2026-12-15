# dog-08: The lease daemon guards every checkpoint, including autosave, and holds what it refuses

Milestone A · plan phase 2.1 · was part of dog-05 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `do_checkpoint` runs the collector and window before lifting. Explicit checkpoints and the 15-second autosave share it. A refused set becomes a held state: the files stay in the Slot, later saves of other paths continue, and inbound sync never overwrites a held path.

**Done when**

1. Staggered rewrite of 3,449 files in a leased Slot: autosave never publishes more than the threshold; the Delta id stops advancing once the window trips.
2. An explicit checkpoint of 100 changed files replies `Refused` with signal and counts; the files are still in the Slot.
3. While a set is held, `do_sync` skips held paths even when the Delta's ref advanced, and reports them.
4. Unrelated files that were already dirty before a bulk change are saved or held by the same rule as any other path: nothing is published as a side effect of an approval for other paths.
5. A forced full rescan (watcher overflow) produces the same decision as the journal path.
6. The daemon advertises `bulk_guard` in `hello`.

**Files.**
- May touch: `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/tests/bulk_save_lease.rs`, `changelog.d/dog-08.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/bulk_save_lease.rs`, `changelog.d/dog-08.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 280, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_lease`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary; data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-07, dog-05, dog-02

**Stop if.** The lazy-Slot path (`lazy_slot.rs` `changed_paths`) cannot supply contents to the collector without a full read. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-08.md`, in this pull request; the milestone's closing item compiles it.
