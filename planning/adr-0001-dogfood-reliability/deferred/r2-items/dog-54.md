# dog-54: Destructive-operation tests prove what GC must never remove, with a mutation for each

Milestone C · plan phase 5.2 · was part of dog-27 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Test-only. One suite; automatic GC (dog-57, dog-58) may not start before it is green.

**Done when**

1. For `gc`, `gc --all`: every named Delta reads back byte-identical. For `gc --prune-landed`: Deltas it is meant to drop are dropped (positive control) and every other one reads back.
2. Forced interleavings using dog-03's barrier: a publish from each of the four publishers during a sweep survives.
3. A Slot held by a live lease, a held set, and pending recoveries survive every mode; selected garbage beside each is removed.
4. A Delta reachable only from the op log within the undo window survives (this fails today if GC ignores the op log: then it is dog-55's first test).
5. The pull request lists, per test, the mutation applied in a throwaway worktree (one protection disabled) and the failing output. No protection is removed from the repository to make a mutation easier.

**Files.**
- May touch: `crates/vepo-cli/tests/gc_destructive.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`, `crates/*/src/**`, `scripts/**`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/gc_destructive.rs`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (tests only).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test gc_destructive`; `python3 scripts/reliability_harness.py`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None in the change; it gates automatic GC. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-45, dog-24

**Stop if.** A test exposes a real defect: stop and report it; its fix is dog-55 or a new item. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).
