# dog-23: Two builds are compared like for like

Stats · r2 dog-48 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The comparison, as a pure function over the model's inputs.

**Done when**

1. Rows are keyed by (operation, backend, slot state, files-changed bucket); only keys present in both builds are compared.
2. A key with fewer than 20 samples on either side: `insufficient: true` with both counts, `change_percent: null`.
3. Which builds: `current` is the running binary's (sha, dirty). `previous` is the clean build, other than current, with the most recent event in the window. Dirty and `unknown` builds are never chosen as `previous`. If current is itself dirty or unknown, the comparison says so and still runs.
4. `--compare <a> <b>` selectors: a sha prefix of 7 or more characters matching exactly one build with events; `dirty:<prefix>` for a dirty build; `unknown` for the unknown build. An ambiguous or unmatched selector is an error that lists the builds with events (sha, clean flag, count).
5. A baseline of zero microseconds gives `change_percent: null`, distinct from a missing key.
6. Same inputs: byte-identical output; rows ordered by key.

**Files.**
- May touch: `crates/vepo-core/src/stats_compare.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-23.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/stats_compare.rs`, `changelog.d/dog-23.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 250, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats_compare`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-21

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-23.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
