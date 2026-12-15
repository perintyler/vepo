# dog-13: The lease daemon records every save it attempts: checkpoint, autosave, sync and end

Producers · r2 dog-36 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The second publisher. Daily clients save through the daemon, so most `save` events will come from here.

**Done when**

1. An explicit checkpoint, an autosave, an inbound sync and the final capture of `lease end` each record one `save` with the right origin when there was something to save or sync, and nothing when there was not. A daemon idle for 100 autosave ticks writes no event.
2. Each records journal or rescan; a rescan carries the reason (`overflow`, `cookie_timeout`, `first_scan`, `other`).
3. A failed checkpoint records outcome `failed` or `refused_head` once per distinct failure, not once per tick: an autosave that keeps failing for the same reason records the first failure and the recovery.
4. The daemon uses `save_metrics` from dog-12 for its payload.
5. The daemon's events carry the **daemon's** build. A request may carry the client's `op` (dog-14); when it does, the `save` has it as `parent_op`.
6. Setting change with a live daemon: recording turned off in the config stops the daemon's events within 10 seconds, and back on resumes them (real daemon, real file).
7. `SIGKILL` of the daemon mid-checkpoint: earlier events read back; a restarted daemon appends.
8. Privacy probe through the real daemon: files named with markers are edited in a leased Slot and checkpointed; no marker in the events (raw, hex, base64). The `last_autosave_error` text the daemon keeps for `lease ls` is not copied into any event.

**Files.**
- May touch: `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/tests/events_lease.rs`, `changelog.d/dog-13.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/tests/events_lease.rs`, `changelog.d/dog-13.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_lease`; `cargo test -p vepo-cli --test lifecycle_chaos`; `cargo build --release && python3 scripts/perf_gate.py` before and after, in the pull request. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-12

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-13.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
