# dog-19: FSKit mounts and dying lease daemons hand refused work to recovery too

Milestone A · plan phase 2.2 · new in revision 2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Two cases where rename is not available. An FSKit mount has no Slot lock and tears down its image; a lease daemon that dies with a held set leaves a Slot that the pool may reuse (finding 5).

**Done when**

1. A stopped FSKit mount with unsaved changes copies the changed files (paths, bytes, modes, deletions list) into the recovery directory before teardown and records them as `preserved` (decision 11, option a).
2. When a lease daemon first holds a set, it writes a `held` record pointing at the Slot in place; a clean release removes it.
3. After SIGKILL of that daemon, the Slot is not reallocated while its `held` record exists, and `reconcile` turns the record into `preserved` by moving the Slot aside.
4. A snapshot that cannot be completed (disk full) blocks the teardown and reports, rather than tearing down.

**Files.**
- May touch: `crates/vepo-project/src/mac_fskit.rs`, `crates/vepo-project/src/mac_skeleton.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/src/mount.rs`, `crates/vepo-cli/tests/recover_handoff.rs`, `changelog.d/dog-19.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/recover_handoff.rs`, `changelog.d/dog-19.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 280, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_handoff`. Mac run, before merge, on a Mac with a scratch `HOME`: the FSKit case of `recover_handoff` on macOS 15 with the extension enabled, and `cargo test -p vepo-cli --test lifecycle_chaos`.

**Risk.** Data-loss path; Darwin-specific. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-18

**Stop if.** FSKit cannot be exercised on the hosted runner and the owner's Mac run is not available: the item waits, it is not merged on hosted evidence alone. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-19.md`, in this pull request; the milestone's closing item compiles it.
