# dog-25: Notes are stored apart from events

Notes · r2 dog-51 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A notes store in `vepo-core`. Notes hold the user's own words, so they live in their own directory and are not governed by the recording switch.

**Done when**

1. A note: id, time, text (up to 2,000 characters), source (`cli` or `mcp`), state (`open` or `resolved`), store id (optional), and the `op` and kind of the most recent event for that store written in the 10 minutes before the note (strictly less than 10 minutes; if two events share a time, the later in file order).
2. Notes are scoped by the raw store id, read from `.vepo/store-id`; writing a note creates that file if absent (the user asked to store something). No note text, and nothing derived from it, is ever written under `<data>/events/`: a test writes a note with a marker and a `command` event in the same process and searches the events directory.
3. One file per note under `<data>/notes/`, written by temp file and rename, 0600.
4. `list(scope, since, include_resolved)` orders by time then id; `resolve(id)` is idempotent and returns whether it changed anything; an unknown id is a typed error.
5. With recording off, notes work and carry no operation link.
6. A binary built before this item is unaffected by a `notes/` directory (it never reads the data directory).

**Files.**
- May touch: `crates/vepo-core/src/notes.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-25.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/notes.rs`, `changelog.d/dog-25.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core notes`. Mac run before merge: `cargo test -p vepo-core notes` (file modes).

**Risk.** Stores user-written text beside telemetry. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-23

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-25.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
