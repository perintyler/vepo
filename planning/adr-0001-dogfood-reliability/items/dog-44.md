# dog-44: GC can compute what it would delete without locking writers or deleting

Milestone B · plan phase 4 · was part of dog-23 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Today the store's dry run takes the exclusive lock, skips blob marking and reports zero bytes. A read-only mark that returns the candidate set, used by both the estimate and the real sweep (finding 7).

**Done when**

1. `gc_candidates()` returns unreferenced Deltas and blobs under a shared lock and a read transaction; a writer publishing during it is not blocked (a test publishes 100 Deltas while it runs and bounds their latency).
2. The real prune deletes exactly the candidate set computed under its exclusive lock, by the same function.
3. On a quiescent store, candidates before a real `gc` equal what it deleted.
4. The existing assertion that a dry run frees nothing is kept; the estimate is a separately named result.
5. A Delta record that cannot be read makes the mark fail, and a failed mark deletes nothing.

**Files.**
- May touch: `crates/vepo-core/src/store.rs`, `changelog.d/dog-44.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `changelog.d/dog-44.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 240, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core store`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** GC reachability. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-15

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-44.md`, in this pull request; the milestone's closing item compiles it.
