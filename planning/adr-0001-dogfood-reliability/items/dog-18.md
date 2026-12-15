# dog-18: Recording overhead is measured per command, with recording on and off

Producers · r2 dog-41 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The plan's budget is median added time per command. Measured with matched processes, since changing a client's environment does not change a daemon that is already running.

**Done when**

1. `scripts/perf_gate.py --events-overhead` runs, for each of `read`, `edit`, `run -- true` (no lease), `run -- true` (leased), and a checkpoint of 20 dirty files: two arms, recording off and on, each with its own repository, data directory, Slot pool and (where used) its own lease daemon started with that arm's setting. Arms alternate in ABBA order; 200 pairs per command; dirty inputs are reset before each run.
2. It verifies the arms: after the run, the `on` arm's data directory has the expected number of events per command from the client and from the daemon, and the `off` arm's data directory does not exist.
3. Reported per command: median of the paired differences, with the two medians and the event count. Pass is **under** 1.0 ms; exactly 1.0 fails.
4. Where it runs (owner decision 5): on the owner's Mac and on one named Linux machine, from a release build, with the full output attached to the pull request. CI is not changed. A cargo test runs the mode with 3 pairs to keep it working and asserts no threshold.
5. The existing targets, thresholds and default output of `perf_gate.py` are unchanged (the saved baseline compares equal in structure before and after).

**Files.**
- May touch: `scripts/perf_gate.py`, `crates/vepo-cli/tests/perf_gate_events.rs`, `changelog.d/dog-18.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/tests/perf_gate_events.rs`, `changelog.d/dog-18.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 255, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo build --release && python3 scripts/perf_gate.py --events-overhead`; `cargo test -p vepo-cli --test perf_gate_events`. Mac run before merge: the `perf_gate.py` command above, full output in the pull request; and once on a Linux machine.

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-17

**Stop if.** A command's median difference is 1.0 ms or more: stop and report the table. Do not raise the budget. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-18.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
