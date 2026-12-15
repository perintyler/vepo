# dog-17: `vepo gc` and a daily storage sample are recorded

Producers · r2 dog-40 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Two maintenance facts, numbers only: what a cleanup freed, and how big things are over time.

**Done when**

1. A real `vepo gc` (any mode) records one `gc`: mode enum, Deltas pruned, blobs pruned, bytes freed as the command already computes them, duration. `--dry-run` records no `gc` and, as an excluded command, no `command`.
2. A `storage` sample: store bytes (`.vepo/objects` + database), per-repository cache bytes, Slot pool bytes for this repository, each optional. Taken by `vepo gc` and by the lease daemon after its first successful checkpoint of a UTC day, off the request path. Never by an ordinary foreground command, `stats` or `notes`.
3. At most one sample per store per UTC day across processes (a marker file in the data directory, created exclusively).
4. A directory that cannot be read leaves its field absent; absent is distinct from zero in the decoded event.
5. The sampler is bounded: it stops after 250 ms and records what it has, marking the sample `partial`.

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_maintenance.rs`, `changelog.d/dog-17.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_maintenance.rs`, `changelog.d/dog-17.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 190, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_maintenance`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-16

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-17.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
