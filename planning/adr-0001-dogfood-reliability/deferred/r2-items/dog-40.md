# dog-40: Recovery actions, GC runs and a daily storage sample are recorded

Milestone B · plan phase 3 · was part of dog-19 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Maintenance events, with numbers only.

**Done when**

1. `recover restore` and `recover discard` record `recovery` with the action; fields are state, reason enum, file count bucket and bytes: no path, no Delta name, no id from the registry.
2. `vepo gc` records `gc` (trigger `manual`, mode, objects pruned, bytes freed, duration); `--dry-run` records no `gc` and no `command` event.
3. A `storage` sample (store bytes, cache bytes, pool bytes, pending recoveries) is taken by `vepo gc` and by the lease daemon's first checkpoint of a UTC day; never on the foreground path of an ordinary command.
4. A traversal error while sampling records the sample with that field absent, not the error.

**Files.**
- May touch: `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_maintenance.rs`, `changelog.d/dog-40.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_maintenance.rs`, `changelog.d/dog-40.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_maintenance`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-39, dog-38

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-40.md`, in this pull request; the milestone's closing item compiles it.
