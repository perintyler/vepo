# dog-30: A weekly review script ranks the top three fixes from stats and notes

Milestone C · plan phase 6 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `scripts/weekly_review.py` reads `vepo stats --json` (7 days, and compare current against previous build) and `vepo notes --json`, and writes a Markdown report in the plan's table format. It recommends; it changes nothing.

**Done when**

1. Given fixture stats and notes JSON, the report equals a golden file: Priority, Problem, Evidence, Proposed fix, Success metric.
2. Ranking is severity, then frequency, then estimated impact, as documented at the top of the script; ties are stable.
3. At most three recommendations; a regression with insufficient data is listed under `Watch`, not ranked.
4. Notes that recur (same normalized text three or more times) are grouped with their count.
5. The script makes no network call and writes only the report file it is given.
6. `docs/WEEKLY_REVIEW.md` gives the nine-step routine from the plan, saying which steps the script does (1 to 5) and which a person or agent does (6 to 9).

**Files.**
- May touch: `scripts/weekly_review.py`, `crates/vepo-cli/tests/weekly_review.rs`, `crates/vepo-cli/tests/fixtures/weekly_review/**`, `docs/WEEKLY_REVIEW.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): scripts/weekly_review.py, crates/vepo-cli/tests/weekly_review.rs, docs/WEEKLY_REVIEW.md. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test weekly_review` (runs the script with `python3` against fixtures). Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-25, dog-23

**Stop if.** `vepo stats --json` lacks a field the ranking needs (name it; do not scrape the text report).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
