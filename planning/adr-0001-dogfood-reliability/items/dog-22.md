# dog-22: `vepo stats` prints the report

Stats · r2 dog-47 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Rendering and flags. The model comes from `vepo-core`; the CLI measures live sizes and passes them in.

**Done when**

1. Text for the golden model equals `crates/vepo-cli/tests/fixtures/stats/default.golden.txt` at 80 columns: sections Usage, Performance, Overhead, Declaration coverage, Reliability, Storage, in the plan's layout. Suppressed rows print `n/a (<samples> samples)`.
2. `--since <dur>` (default `7d`), `--all`. `--performance`, `--coverage`, `--safety`, `--storage` each print one section; two of them together is a usage error.
3. `--json` prints exactly the model and nothing else on stdout.
4. Zero events: the text says what is recorded, where the files are and how to turn recording off; Storage still shows live sizes. Recording off: it says so first.
5. Live sizes: store, per-repository caches and this repository's Slot pool, each bounded to 250 ms and shown as `unknown` if not finished. "Reclaimable" is not shown (deferred).
6. `vepo stats` writes nothing: a test snapshots every file's size and modification time under the data directory and the repository before and after, and runs it under a read-only data directory.
7. `stats` is in `help-all` and is excluded from `command` events (dog-09's list is exhaustive, so this is a compile-time fact).

**Files.**
- May touch: `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/stats_cli.rs`, `crates/vepo-cli/tests/fixtures/stats/default.golden.txt`, `changelog.d/dog-22.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/tests/stats_cli.rs`, `crates/vepo-cli/tests/fixtures/stats/default.golden.txt`, `changelog.d/dog-22.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 265, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test stats_cli`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-21, dog-18

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-22.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
