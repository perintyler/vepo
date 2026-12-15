# dog-06: Events are appended safely from many processes and read back in order

Event store · r2 dog-31 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `events_store::record(&Event)` and `events_store::read(window)`, in the chosen design.

**Done when**

1. 8 processes × 1,000 events: all read back, none torn; a reader running during the writes sees only whole events.
2. `SIGKILL` during an append loop: every acknowledged event reads back; a trailing partial record is skipped and counted; later appends succeed.
3. `record` when recording is off returns before touching the filesystem (a test asserts no `open`, by running under a directory that does not exist and is not created).
4. Failure is bounded and silent: with the data directory read-only, full (a tiny tmpfs or a quota), or the day's file replaced by a directory, `record` returns within 5 ms (measured in the test, 50 runs, maximum) and the caller sees no error. A process-wide counter of dropped events is kept and written as a field of the next event that succeeds.
5. `read` returns events ordered by time then by position; it skips events whose `schema` it does not know and returns how many it skipped.
6. Files are 0600, inside `<data>/events/`. The item lists every file name pattern it can create.

**Files.**
- May touch: `crates/vepo-core/src/events_store.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-06.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/events_store.rs`, `changelog.d/dog-06.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 250, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events_store`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-05

**Stop if.** The chosen design needs a dependency `vepo-core` does not have. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-06.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
