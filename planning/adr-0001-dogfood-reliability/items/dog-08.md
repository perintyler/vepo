# dog-08: Events older than the retention are removed, safely, by one process at a time

Event store · r2 dog-32 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Retention for the chosen design. This is the one thing in the ADR that deletes by default (owner decision 4).

**Done when**

1. Append-only design: only whole segment files whose **newest** event is older than `events_retention_days` are removed; the current day's segment is never removed. SQLite design (if dog-05 chose it): rows older than the cutoff are deleted in one transaction. The item implements the one that applies.
2. Pruning runs at most once per UTC day, guarded by a lock file; a second process that finds the lock skips without waiting.
3. Only files matching the store's own name patterns, inside `<data>/events/`, are candidates; a foreign file placed there is left alone (test). A segment written by a newer schema is aged out by its file date, not parsed.
4. A writer appending while pruning runs loses nothing (test with a concurrent writer and a 1-day retention under an injected clock).
5. A kill during pruning leaves either the file or no file, and the next run continues.
6. Pruning is never triggered by `vepo stats`, `vepo notes` or `--version`; it is triggered from `record`, after the event is written, at most once per process.

**Files.**
- May touch: `crates/vepo-core/src/events_store.rs`, `changelog.d/dog-08.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/events_store.rs`, `changelog.d/dog-08.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 150, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events_store`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Deletes data (its own event files) by default. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-07

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-08.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
