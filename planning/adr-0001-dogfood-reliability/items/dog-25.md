# dog-25: The installer builds a revision outside the working tree and stages an immutable version

Milestone A · plan phase 1 · was part of dog-02 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `scripts/dogfood-install.sh <rev>`, first half: export, build, smoke test, stage. It does not switch anything yet.

**Done when**

1. It builds from `git archive` of `<rev>` into a temp dir with `VEPO_BUILD_SHA` set; uncommitted changes in the checkout never reach the binary (test: dirty checkout, installed binary says `clean`).
2. Smoke test: `--version --full` equals the full sha and `clean`; `init`, `new`, `edit`, `read`, `run` in a temp repository with a scratch home, data directory and Slot pool.
3. The version directory `versions/<full sha>/` is assembled under a temp name and renamed into place only when complete; an existing one is verified by binary hash and reused, never rewritten.
4. For the first installation (no `current` link), a revision that does not contain `0ed7a5e` is refused. Later installs do not check ancestry.
5. Two installers running at once: one waits on a lock.
6. `VEPO_DOGFOOD_PREFIX` relocates everything, and the script sets `HOME`, `VEPO_DATA_DIR` and `VEPO_SKELETON_DIR` for its children under it.

**Files.**
- May touch: `scripts/dogfood-install.sh`, `crates/vepo-cli/tests/dogfood_install_build.rs`, `changelog.d/dog-25.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `scripts/dogfood-install.sh`, `crates/vepo-cli/tests/dogfood_install_build.rs`, `changelog.d/dog-25.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 180, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test dogfood_install_build` (real build of the current commit, behind `--ignored` on CI if it exceeds the job's time; a stub build otherwise). Mac run, before merge, on a Mac with a scratch `HOME`: `VEPO_DOGFOOD_PREFIX=$(mktemp -d) ./scripts/dogfood-install.sh HEAD`.

**Risk.** Install path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-01

**Stop if.** `git archive` loses something the build needs (submodules, LFS). Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-25.md`, in this pull request; the milestone's closing item compiles it.
