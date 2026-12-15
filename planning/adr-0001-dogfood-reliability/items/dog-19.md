# dog-19: Recovery, GC and store size are recorded

Milestone B · plan phase 3 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `vepo recover` records created, restored and discarded; `vepo gc` records bytes reclaimed, objects pruned and duration; a `storage` event samples store and cache size at most once a day.

**Done when**

1. Each of `recover restore` and `recover discard` records one `recovery` event with the action enum; creation is recorded where the record is registered.
2. `vepo gc` records reclaimed bytes and duration; `--dry-run` records nothing.
3. A `storage` sample (store bytes, cache bytes, Slot pool bytes) is taken on the first command of a day and costs under 5 ms, or is skipped and taken by `vepo gc` instead.
4. None of the three stores a path.

**Files.**
- May touch: `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_maintenance.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/recover.rs, crates/vepo-cli/src/instrument.rs, crates/vepo-cli/tests/events_maintenance.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_maintenance`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-15, dog-09

**Stop if.** Measuring Slot pool size needs a directory walk that exceeds the 5 ms budget.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
