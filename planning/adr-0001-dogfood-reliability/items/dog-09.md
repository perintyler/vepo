# dog-09: Lease end, sync, Slot removal and orphan retirement respect a held save; one flag releases it

Milestone A · plan phase 2.1 · was part of dog-05 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The remaining daemon triggers, and `vepo lease checkpoint <name> --allow-bulk-save`, which approves exactly the held version once.

**Done when**

1. `vepo lease end` and `vepo slot rm` with a held set fail with the refusal and leave the lease and Slot in place; `--no-capture` on end still discards, and says how many held files it discarded.
2. `vepo lease checkpoint <name> --allow-bulk-save` publishes the held set once; a second bulk change is held again.
3. The override names the held version; if a held path changed since the refusal, the daemon replies `Refused` with the new counts.
4. The override never bypasses the HEAD guard.
5. An orphaned lease (repository re-created at the same path) with a held set is not torn down.
6. At a terminal, `vepo lease checkpoint` asks once instead of requiring the flag; without a terminal it requires the flag.

**Files.**
- May touch: `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-project/src/lease_client.rs`, `crates/vepo-cli/tests/bulk_save_lease_lifecycle.rs`, `changelog.d/dog-09.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/bulk_save_lease_lifecycle.rs`, `changelog.d/dog-09.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_lease_lifecycle`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary; data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-08

**Stop if.** `vepo slot rm` has a caller that depends on it never failing. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-09.md`, in this pull request; the milestone's closing item compiles it.
