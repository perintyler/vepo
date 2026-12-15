# dog-29: Automatic GC runs in the background when the policy says so, and records what it did

Milestone C · plan phase 5.2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** When enabled, the lease daemon and ordinary commands ask the policy after they finish and start a detached, low-priority `vepo gc` that reuses the existing GC and publication locks.

**Done when**

1. With `auto_gc` off, no cleanup process is ever started (test counts spawned processes).
2. With it on and the store over threshold, one background cleanup starts; a second trigger while it runs starts none.
3. The foreground command's wall time grows by under 2 ms when a cleanup is triggered.
4. The whole `gc_destructive` suite passes with automatic GC enabled.
5. Each cleanup records a `gc` event with trigger `auto`, bytes reclaimed and duration; `vepo stats --storage` shows the last automatic cleanup.
6. `VEPO_AUTO_GC=off` overrides the config.

**Files.**
- May touch: `crates/vepo-cli/src/auto_gc.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/tests/auto_gc.rs`, `crates/vepo-cli/tests/gc_destructive.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/auto_gc.rs, crates/vepo-cli/src/stats.rs, crates/vepo-cli/tests/auto_gc.rs, crates/vepo-cli/tests/gc_destructive.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test auto_gc`; `cargo test -p vepo-cli --test gc_destructive`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Deletes data without a user command. Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Yes: nothing runs unless `auto_gc = "on"` (RULES R6). Making it the default is owner decision 6, and its own later item.

**Depends on.** dog-28, dog-23, dog-17

**Stop if.** The existing `gc` cannot be rate-limited without changes to `store.rs` or `cas.rs`.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
