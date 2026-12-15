# dog-10: Recovery data survives Slot reuse, process restart and GC

Milestone A · plan phase 2.2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The Slot pool sweeper and `vepo gc` (including `--all`) never remove a registered recovery worktree or the registry.

**Done when**

1. After a recovery is recorded, allocating and releasing every Slot in the pool leaves the worktree intact.
2. The size sweep in `mac_skeleton.rs` skips `.recovery-*` even when the pool is over its size limit.
3. `vepo gc`, `vepo gc --all` and `vepo gc --prune-landed` leave the worktree and record intact, and `--dry-run` does not list them.
4. Killing the process that recorded the recovery (SIGKILL) leaves a listable, restorable record.
5. `vepo gc --json` reports the count and bytes of pending recoveries it skipped.

**Files.**
- May touch: `crates/vepo-project/src/mac_skeleton.rs`, `crates/vepo-project/src/linux_overlay.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/recover_survives.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/tests/recover_survives.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_survives`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** GC and sweeper (data-deleting code). Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-08

**Stop if.** A sweeper other than the two named removes sibling directories of the pool.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
