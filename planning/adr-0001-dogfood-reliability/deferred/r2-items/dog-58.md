# dog-58: When enabled, commands and the lease daemon trigger a cleanup, and it is recorded

Milestone C · plan phase 5.2 · was part of dog-29 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The triggers, the event and the report line.

**Done when**

1. Enabled and over threshold: finishing a command starts one detached worker; the command's wall time grows by under 5 ms (median of 50, same runner, in the pull request).
2. The lease daemon triggers at most once per interval and never during a checkpoint.
3. Positive control: in a fixture with known garbage, an automatic cleanup removes it and `gc_destructive`'s invariants hold while it runs concurrently with each publisher.
4. Disabled (the default): no process is spawned, counted over the whole `agent_contract` suite.
5. Each cleanup records `gc` with trigger `auto`; with recording off it still runs and records nothing. `vepo stats --storage` shows `last_auto_gc` (time, bytes) from the event.
6. The existing cold-build size sweep of the Slot pool is unchanged and documented as separate.

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/src/auto_gc.rs`, `crates/vepo-cli/tests/auto_gc.rs`, `crates/vepo-cli/tests/gc_destructive.rs`, `changelog.d/dog-58.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/src/auto_gc.rs`, `crates/vepo-cli/tests/auto_gc.rs`, `crates/vepo-cli/tests/gc_destructive.rs`, `changelog.d/dog-58.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test auto_gc`; `cargo test -p vepo-cli --test gc_destructive`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Deletes data without a command. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Yes: only when `auto_gc = "on"`. Changing the default is decision 6 and a later item.

**Depends on.** dog-57, dog-40

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-58.md`, in this pull request; the milestone's closing item compiles it.
