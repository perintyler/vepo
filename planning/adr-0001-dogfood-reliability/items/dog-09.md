# dog-09: Every CLI invocation that returns normally records one `command` event

Producers · r2 dog-33 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The wrapper around dispatch, the build identity set at start, and the mapping from subcommand to the closed `Command` enum.

**Done when**

1. `vepo new x` records exactly one `command`: command `new`, outcome `ok`, duration, repository id.
2. The `Command` value comes from an exhaustive `match` on `Cmd` (and on the nested `lease` and `slot` enums) with no wildcard arm, so adding a subcommand without classifying it does not compile.
3. Scoped privacy probe: run `vepo new MARKER1`, `vepo edit x src/MARKER2.ts --replace MARKER3 --with MARKER4` and `vepo run x -- echo MARKER5` through the real binary, then assert no marker appears in any file under `<data>/events/`, searched as raw bytes, as hex and as base64, and that the decoded events contain only the documented fields.
4. Excluded commands, recorded nothing: `--version`, `help-all`, `stats`, `note`, `notes`, `mcp` (the server records per tool), and the `rg` shim. The same test records one event for a neighbouring `vepo new`, proving the recorder is live.
5. A command run outside a repository records with `repo` absent.
6. Proof that a failing recorder is harmless: with `<data>` read-only, `vepo new x` exits 0, and the dropped-events counter is 1 in the next successful event.

**Files.**
- May touch: `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/events_cli.rs`, `changelog.d/dog-09.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_cli.rs`, `changelog.d/dog-09.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_cli`; `cargo test -p vepo-cli --test agent_contract`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-07

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-09.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
