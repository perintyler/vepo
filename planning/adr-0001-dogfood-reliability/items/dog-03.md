# dog-03: Event fields can only be numbers, booleans, times and closed enums, enforced by the compiler

Event contract · r2 dog-29 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The machinery and the shared vocabulary, before any event kind exists. A field type must implement a sealed `Scalar` trait, and `Scalar` is implemented only for integers, `bool`, a timestamp, opaque ids, and enums declared through one macro. There is no implementation for strings, paths, byte arrays, slices or vectors.

**Done when**

1. A `payload!` macro defines a payload struct and emits, per field, a compile-time assertion that the field's type is `Scalar` (or `Option` of one). A `compile_fail` doc test shows a `String` field, a `PathBuf` field, a `[u8; 32]` field and a `Vec<u8>` field are each rejected.
2. Opaque ids (`RepoId`, `OpId`) are newtypes over fixed-size integers whose only constructors are in `events_ids` (dog-07); they cannot be built from a string or bytes elsewhere.
3. Shared enums, each with an explicit `other` (and, where input can be invalid, `unknown`): `Command` (one variant per CLI subcommand, plus `other`), `Tool` (one per MCP tool, plus `vepo_note`, `unknown`, `malformed`), `Language` (from a file extension: includes `typescript`, `javascript`, `python`, `rust`, `go`, `swift`, `ruby`, `erb`, `vue`, `json`, `yaml`, `toml`, `markdown`, `other`), `Backend`, `ErrorCategory` (`head_moved`, `conflict`, `not_found`, `usage`, `io`, `timeout`, `child_failed`, `other`), `Tier` (`declaration`, `line`, `blob`), `SaveOrigin`, `SaveOutcome`, `SlotState`.
4. Size buckets are enums with fixed, documented boundaries: files changed (`0`, `1`, `2-9`, `10-99`, `100-999`, `1000+`), tracked files and bytes likewise; the boundary values are tested on both sides.
5. The header every event carries: `schema: u16`, `time` (UTC milliseconds), `build: BuildId`, `repo: Option<RepoId>`, `op: OpId`, `parent_op: Option<OpId>`.
6. Serialization of every enum is a fixed lowercase token; a test pins each token so a rename is a visible diff.

**Files.**
- May touch: `crates/vepo-core/src/events.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-03.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/events.rs`, `changelog.d/dog-03.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 250, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events` (includes the `compile_fail` doc tests). Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-02

**Stop if.** A consumer needs a field that cannot be expressed as a number, boolean, time or closed enum. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-03.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
