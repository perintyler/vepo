# dog-24: Recovery data survives Slot reuse, kills at every step, and every GC mode

Milestone A · plan phase 2.2 · was part of dog-10 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The sweepers and `vepo gc` account for registered recoveries explicitly, and the proof is that a restore still works afterwards.

**Done when**

1. After each of: filling and releasing the whole Slot pool; the size sweep with the pool over its limit; the legacy non-Slot cleanup; `gc`, `gc --all`, `gc --prune-landed`: `recover restore` of a prior record still produces the same Delta.
2. Positive control in the same test: an unregistered stale directory beside it **is** swept.
3. `gc --dry-run` does not list recoveries as reclaimable; `gc --json` reports pending recoveries as count and bytes.
4. The base commit's objects a record needs remain readable after `gc --all` (Slots link Git objects to the host).
5. Kill at each transition of dog-17 and dog-19 followed by a sweep leaves a restorable record.

**Files.**
- May touch: `crates/vepo-project/src/mac_skeleton.rs`, `crates/vepo-project/src/linux_overlay.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/recover_survives.rs`, `changelog.d/dog-24.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/recover_survives.rs`, `changelog.d/dog-24.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 190, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_survives`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run, before merge, on a Mac with a scratch `HOME`: `cargo test -p vepo-cli --test recover_survives` (the sweeper is `mac_skeleton.rs`).

**Risk.** GC and sweepers. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-23, dog-19

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-24.md`, in this pull request; the milestone's closing item compiles it.
