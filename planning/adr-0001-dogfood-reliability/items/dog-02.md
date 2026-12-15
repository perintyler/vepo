# dog-02: A per-user data directory, a user config file, and the recording switch

Identity · r2 dog-16, dog-32 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Where recorded data lives, where user-level settings live, and the rule for whether anything is recorded. The rule for bad input is: do not record.

**Done when**

1. `data_dir()` is `$VEPO_DATA_DIR`, else `$XDG_DATA_HOME/vepo`, else `~/.local/share/vepo`; created 0700 on first write. With `HOME` unset and no override it returns an error, never a temp dir.
2. `user_config()` reads `$XDG_CONFIG_HOME/vepo/config.toml`, else `~/.config/vepo/config.toml`. Keys in this item: `events` (`on` or `off`), `events_retention_days` (integer ≥ 1, default 90).
3. `recording()` resolves, in order: `VEPO_EVENTS=on|off` (an explicit choice wins either way); else the config value; else on. A config file that does not parse, an unknown `events` value, a retention below 1, or any other value of `VEPO_EVENTS`: **off**, with one warning on stderr that names the file or variable and none of its contents.
4. `recording()` reads at most one small file and creates nothing. A test runs every public function of this item with recording off and asserts the data directory does not exist afterwards.
5. The result is cached per process for at most 5 seconds, so a long-running daemon follows a changed setting without re-reading on every operation.

**Files.**
- May touch: `crates/vepo-core/src/data_dir.rs`, `crates/vepo-core/src/user_config.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-02.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/data_dir.rs`, `crates/vepo-core/src/user_config.rs`, `changelog.d/dog-02.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core data_dir`; `cargo test -p vepo-core user_config`. Mac run before merge: `cargo test -p vepo-core data_dir` (directory modes on APFS).

**Risk.** Decides whether anything is recorded. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-01

**Stop if.** The owner answers decision 2 (where user settings live) differently. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-02.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
