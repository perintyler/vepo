# dog-51: Notes are stored apart from events, with the context they were written in

Milestone C · plan phase 5.1 · was part of dog-25 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A notes store in `vepo-core`, usable by the CLI and MCP.

**Done when**

1. A note has id, time, text, source (`cli` or `mcp`), state, `repo_id`, and optionally the `op_id` and kind of the latest event in that repository within the previous 10 minutes (at exactly 10 minutes: not linked; two events at the same time: the later written).
2. Notes live in `notes/` under the data directory, written atomically, 0600; nothing under `events/` ever contains note text (a `command` event is written in the same test and inspected).
3. `list(filter)` supports repository, since, and include-resolved; `resolve(id)` is idempotent; unknown id is a typed error.
4. Notes work with recording off; they then carry no operation link.
5. An older build that does not know `notes/` is unaffected by its presence.

**Files.**
- May touch: `crates/vepo-core/src/notes.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-51.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/notes.rs`, `changelog.d/dog-51.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 190, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core notes`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Holds user-written text next to telemetry: isolation. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-48

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-51.md`, in this pull request; the milestone's closing item compiles it.
