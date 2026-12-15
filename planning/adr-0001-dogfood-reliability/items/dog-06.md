# dog-06: `vepo open` and live mounts hold a bulk save until it is confirmed

Milestone A · plan phase 2.1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The two interactive write-back loops (`vepo open` in `main.rs`, `vepo mount` in `mount.rs`) evaluate the guard on each incremental capture. `vepo open` asks at the terminal. A mount daemon has no terminal: it holds the edits, as it already does when HEAD moves, and says how to release them.

**Done when**

1. `vepo open`: 100 files changed in one poll are not lifted until the user answers `y`; on `n` the session continues with the edits held.
2. `vepo mount`: a bulk change is held, one line is logged, and `vepo mount <name> --allow-bulk-save` (or the switch file it writes) releases exactly the held set.
3. If the editor or mount exits with held edits, the checkout is preserved through the existing `preserve_slot` path and the message says where.
4. Edits under the thresholds keep lifting while nothing is held.
5. After this item, every caller of `capture_writes` that writes to a Delta is covered: a test enumerates the write-back paths (run, lease checkpoint, lease end, open, mount) and fails if one is missing a bulk-save case.

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/mount.rs`, `crates/vepo-cli/tests/bulk_save_interactive.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/tests/bulk_save_interactive.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_interactive`; `cargo test -p vepo-cli --test webapp_serve`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Safety boundary; data-loss path. Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-05

**Stop if.** `vepo serve` or another command turns out to be a sixth write-back path.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
