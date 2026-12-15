# dog-59: A weekly review script ranks at most three fixes from a week of stats and notes

Milestone C · plan phase 6 · was part of dog-30 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `scripts/weekly_review.py` reads JSON only and writes one Markdown report. It recommends; it changes nothing.

**Done when**

1. It runs `vepo stats --since 7d --json` and `vepo notes --since 7d --resolved --json` itself (or takes both as files), so resolved and open notes of the week are both seen.
2. Report columns: Priority, Problem, Evidence, Proposed fix, Success metric. Sections: Top three; Watch (insufficient data); Recurring errors (failed operations by category with counts); Notes (grouped).
3. Severity is a fixed table at the top of the script (data-safety signals, then regressions, then fallbacks, then storage); then frequency; then estimated impact as occurrences × median cost. Ties by name.
4. Notes are grouped when their text is equal after lowercasing and collapsing whitespace; groups of three or more are listed with a count.
5. With fixture inputs and a fixed clock the report equals the golden file.
6. A test runs it against a real `vepo` in a scratch home and asserts the data directory is byte-identical afterwards and no socket was opened.
7. `docs/WEEKLY_REVIEW.md` writes out the nine steps in full, marking 1 to 5 as the script's and 6 to 9 as the reviewer's, each with the command to run.

**Files.**
- May touch: `scripts/weekly_review.py`, `crates/vepo-cli/tests/weekly_review.rs`, `crates/vepo-cli/tests/fixtures/weekly_review/stats.json`, `crates/vepo-cli/tests/fixtures/weekly_review/notes.json`, `crates/vepo-cli/tests/fixtures/weekly_review/expected.md`, `docs/WEEKLY_REVIEW.md`, `changelog.d/dog-59.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `scripts/weekly_review.py`, `crates/vepo-cli/tests/weekly_review.rs`, `crates/vepo-cli/tests/fixtures/weekly_review/stats.json`, `crates/vepo-cli/tests/fixtures/weekly_review/notes.json`, `crates/vepo-cli/tests/fixtures/weekly_review/expected.md`, `docs/WEEKLY_REVIEW.md`, `changelog.d/dog-59.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 240, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test weekly_review`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-52

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-59.md`, in this pull request; the milestone's closing item compiles it.
