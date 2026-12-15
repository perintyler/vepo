# dog-38: Run and lease events say whether the Slot was cold, warm, reused or rebuilt, and why

Milestone B · plan phase 3 · was part of dog-16 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A defaulted method on the `Projector` trait reports the mount's outcome, so backends that do not implement it report `other` without being edited.

**Done when**

1. macOS skeleton: first run `cold`; second `warm`; after a lockfile change `rebuilt: lockfile_changed`; after a base change either `rolled_forward` or `rebuilt: base_changed`, whichever the projector did.
2. Linux overlay: reports what it does (fresh upper and work directories every mount) with its own enum values, not the macOS ones.
3. FSKit, VM, remote, plugin and lazy Slots report `other`.
4. A mount that fails before completing records the failure with the phase reached.
5. Backend is on every `run`, `lease_checkpoint` and `mount_save` event.

**Files.**
- May touch: `crates/vepo-project/src/mac_skeleton.rs`, `crates/vepo-project/src/linux_overlay.rs`, `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/tests/events_slot.rs`, `changelog.d/dog-38.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/events_slot.rs`, `changelog.d/dog-38.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 240, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_slot`; `cargo test -p vepo-project`. Mac run, before merge, on a Mac with a scratch `HOME`: `cargo test -p vepo-cli --test events_slot` (the macOS projector).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-36, dog-35

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-38.md`, in this pull request; the milestone's closing item compiles it.
