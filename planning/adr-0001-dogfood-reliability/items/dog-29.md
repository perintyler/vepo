# dog-29: The event schema is typed, closed, and has a checked catalog

Milestone B · plan phase 3 · was part of dog-12 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Every event kind and field is defined before anything produces or consumes one (findings 9 and 15). Fields are numbers, booleans, timestamps and closed enums. A test checks `docs/EVENT_SCHEMA.md` against the types.

**Done when**

1. Kinds: `command`, `run`, `lease_checkpoint`, `sync`, `mount_save`, `mcp_tool`, `refused_save`, `recovery`, `gc`, `storage`. Every event has schema, time, `build` (of the process that wrote it), `repo_id`, `op_id`, and optionally `parent_op` and `peer_build`.
2. No type in the module contains `String`, `PathBuf` or `Vec<u8>` (compile-time check by a test that walks the serialized schema description).
3. Enums with an open world map unknown values to `other`: language (from extension), backend, error category, refusal reason, rebuild reason, tool name, command name.
4. The workload-size bucket, change counts and phase names that stats and the synthetic workloads will need are fields now (files changed bucket, tracked-files bucket, bytes bucket, six phases).
5. `docs/EVENT_SCHEMA.md` lists every kind and field; the test fails when the two differ.
6. A reader skips events with an unknown schema number and counts them.

**Files.**
- May touch: `crates/vepo-core/src/events.rs`, `crates/vepo-core/src/lib.rs`, `docs/EVENT_SCHEMA.md`, `changelog.d/dog-29.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/events.rs`, `docs/EVENT_SCHEMA.md`, `changelog.d/dog-29.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-16

**Stop if.** A consumer in dog-43 needs a field that cannot be expressed without free text. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-29.md`, in this pull request; the milestone's closing item compiles it.
