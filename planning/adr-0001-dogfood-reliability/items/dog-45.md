# dog-45: `vepo gc --dry-run` reports real numbers, by category

Milestone B · plan phase 4 · was part of dog-23 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Byte categories with one definition each: store objects, Delta rows, per-repo caches, external indexes, Slot pool.

**Done when**

1. `gc --dry-run --json` reports bytes per category from the candidate set and the cache inventory; a real `gc --json` reports bytes actually freed per category.
2. On a quiescent fixture the two agree per category for objects and caches; SQLite compaction is reported separately and excluded from the equality.
3. CAS reports logical bytes of candidates for the estimate and bytes of successful deletions for the real run.
4. Under concurrent writes, the real run may free less than the estimate and never deletes a non-candidate.

**Files.**
- May touch: `crates/vepo-core/src/cas.rs`, `crates/vepo-core/src/store.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/gc_estimate.rs`, `changelog.d/dog-45.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/gc_estimate.rs`, `changelog.d/dog-45.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test gc_estimate`; `cargo test -p vepo-core cas`; `python3 scripts/reliability_harness.py --only incident_02_live_slot_real_gc`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** GC. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-44, dog-40

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-45.md`, in this pull request; the milestone's closing item compiles it.
