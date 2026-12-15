# dog-05: Append-only files and SQLite are measured against each other

Event store · r2 dog-30 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Tests only, as the plan asks. Two throwaway implementations under `crates/vepo-core/tests/`, one result, one choice. Expected winner, to be confirmed or overturned by the numbers: append-only daily segment files (one `write` per event, no second database opened per command, retention by deleting whole old segments).

**Done when**

1. Both designs run: 1 writer × 10,000 appends (median and p99 per append, in a process that opens, appends once and exits, since that is what a CLI command does); 8 processes × 1,000 appends; a 90-day range read over 200,000 events; a kill (`SIGKILL`) during an append loop followed by a read.
2. Acknowledged-write rule for the kill test: every event whose append call returned before the kill is read back; at most one trailing partial record exists and the reader skips it.
3. Choice rule, applied in order: (1) no acknowledged event lost and no corruption in the 8-process and kill tests; (2) median open-append-exit under 0.2 ms on both runners; (3) the simpler retention; (4) fewer files. If neither passes (1) and (2), the item reports and stops; nothing is chosen.
4. The pull request states the numbers from the owner's Mac and from one Linux machine (named, with CPU and filesystem), the rule's outcome, and the total lines of throwaway code.
5. Neither implementation is referenced from `src/`; dog-06 writes the chosen design fresh, and counts its lines.

**Files.**
- May touch: `crates/vepo-core/tests/events_design.rs`, `changelog.d/dog-05.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`, `crates/*/src/**`, `scripts/**`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/tests/events_design.rs`, `changelog.d/dog-05.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (tests only).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core --release --test events_design -- --ignored --nocapture`. Mac run before merge: the same command; and once on a Linux machine.

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-04

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-05.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
