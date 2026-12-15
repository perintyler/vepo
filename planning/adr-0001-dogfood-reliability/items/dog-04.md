# dog-04: The event kinds, who writes each, and how many: one catalog, checked

Event contract · r2 dog-29 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The payload of each kind, and the counting rules that say which process writes it. Fixed here so producers cannot double count (second review, finding 12).

**Done when**

1. Kinds and writers. `command`: the CLI process, exactly one per invocation that is not excluded. `mcp_tool`: the MCP server, exactly one per `tools/call` or malformed request. `run`: the process that executed the child command (the CLI or MCP server, for leased and ordinary runs alike), exactly one per run. `save`: the process that attempted to publish (ordinary run: the CLI or MCP server; lease: the daemon; `open` and `mount`: their loops), one per attempt that had something to save. `gc`: the CLI, one per real `vepo gc`. `storage`: at most one per store per UTC day.
2. `run` payload: backend, slot state, six phase durations in microseconds (projection, execution, capture, lifting, publication, teardown) each optional, total, exit class (`ok`, `child_failed`, `refused`, `error`), capture on or off, leased or not, and `daemon_events` (`yes`, `no`, `n/a`) saying whether the lease daemon it used reports events.
3. `save` payload: origin (`run`, `checkpoint`, `autosave`, `sync`, `end`, `open`, `mount`), outcome (`saved`, `refused_head`, `failed`), journal or rescan, duration, files added, modified and deleted (counts and bucket), bytes bucket, per-language tier counts as a fixed-size table indexed by `Language` × `Tier`, and two flags: `large_changed` (≥ 100 changed) and `large_deleted` (≥ 50 deleted).
4. Failure counting: a top-level failure is counted from `command` and `mcp_tool` only. `run` and `save` carry their own outcomes for breakdowns and are never added to the failure total.
5. `parent_op` links a `run` to its `command` or `mcp_tool`, and a `save` to its `run` when there is one (autosave has none).
6. `docs/EVENT_SCHEMA.md` lists every kind, field, type, unit and enum token. A test generates the same list from the types and fails on any difference, in either direction.
7. A table in the document, also checked by the test's fixture: for each of ordinary run, leased run (CLI), leased run (MCP), unleased MCP run, autosave, explicit checkpoint, `open` save, `mount` save, a failed command, a malformed MCP request: the exact set of events expected, for client and daemon on the same build and for a daemon that predates events.

**Files.**
- May touch: `crates/vepo-core/src/events_kinds.rs`, `crates/vepo-core/src/lib.rs`, `docs/EVENT_SCHEMA.md`, `changelog.d/dog-04.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/events_kinds.rs`, `docs/EVENT_SCHEMA.md`, `changelog.d/dog-04.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events_kinds`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-03

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-04.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
