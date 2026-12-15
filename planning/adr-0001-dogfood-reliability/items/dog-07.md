# dog-07: Repositories and operations are identified without naming them

Event store · r2 dog-31 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `RepoId` and `OpId`. A repository is identified by a random per-store identity, not by its path, so a repository re-created at the same path is a different one (second review, finding 13).

**Done when**

1. `.vepo/store-id` holds 32 random bytes (hex), created atomically the first time an id is needed **and recording is on**; two processes racing end with one value. With recording off it is never created and `repo` is absent from nothing, because nothing is written.
2. `RepoId` = keyed BLAKE3 (first 128 bits) of the store id, with a random 32-byte key at `<data>/key` (0600), created the same way. Known-answer test with a fixed key and store id; a different key gives a different id.
3. Deleting a repository and creating a new one at the same path gives a different `RepoId`.
4. `OpId` is 128 random bits per operation, from the OS. It is not derived from arguments, a JSON-RPC id, a Delta id or a name.
5. The module does not use the unkeyed path hashes in `vepo-project` (lease socket names, Slot pool names), the repository's directory name, or a Delta id.
6. A store at `e0d2e0c` format with a `store-id` file added opens and works in a binary built from `main` before this item (compatibility fixture), and `vepo gc --all` there leaves the file.
7. If the key file is lost, a new key is made: old events keep their old ids and simply no longer match. Documented, tested.

**Files.**
- May touch: `crates/vepo-core/src/events_ids.rs`, `crates/vepo-core/src/events.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-07.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/events_ids.rs`, `crates/vepo-core/src/events.rs`, `changelog.d/dog-07.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 190, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events_ids`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-06

**Stop if.** No existing dependency of `vepo-core` provides OS randomness. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-07.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
