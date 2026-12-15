# dog-31: The event store appends safely from many processes and identifies repositories without naming them

Milestone B · plan phase 3 · was part of dog-12 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The chosen design, behind `events::record(event)` and `events::read(window)`.

**Done when**

1. 8 processes × 1,000 events: none lost, none torn; a reader running meanwhile sees only whole events.
2. A kill during append leaves a store whose earlier events read back and whose later appends succeed.
3. `repo_id` is a keyed BLAKE3 of the canonical repository path with a random 32-byte key in the data directory (0600). Known-answer test with a fixed key; a different key gives a different id; two processes starting at once on a fresh directory end with one key.
4. It does not reuse the unkeyed path hashes in `vepo-project` (`lease_client`, Slot pool), the repository's name, or a Delta id.
5. `op_id` is random, unrelated to arguments, JSON-RPC ids or names.
6. Unwritable, full or corrupt store: `record` returns within 5 ms and the caller's operation succeeds; lock waits are bounded.
7. Every file the store creates (sidecars included) is covered by the marker test of dog-29's types.

**Files.**
- May touch: `crates/vepo-core/src/events_store.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-31.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/events_store.rs`, `changelog.d/dog-31.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 280, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events_store`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-30

**Stop if.** A random key needs a crate that is not already a dependency of `vepo-core` (`Cargo.toml` and `Cargo.lock` then change: widen first). Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-31.md`, in this pull request; the milestone's closing item compiles it.
