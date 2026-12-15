# dog-12: A local event store records structured events safely from concurrent processes

Milestone B · plan phase 3 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `vepo_core::events` defines the event schema and a recorder that appends to `~/.local/share/vepo/events/`. The item first measures append-only files against SQLite and builds the winner (owner decision 4).

**Done when**

1. `crates/vepo-core/examples/events_bench.rs` measures both designs for single-writer append latency, 8 concurrent writers, and a 90-day range query over 200,000 events; the numbers and the choice are in the module's doc comment.
2. Eight processes each recording 1,000 events lose none and corrupt none.
3. An event carries: schema version, time, build (version, sha, dirty), opaque repo id, opaque operation id, kind, and a typed payload.
4. The schema has no field of type path or free string except closed enums; a test serializes one of every event kind built from inputs containing a file name, a path, a command argument and an error message, and asserts none of those strings appears in the stored bytes.
5. The repo id is a keyed hash of the canonical repo path with a per-installation random key stored in the data directory (mode 0600); the same repo gives the same id across runs and the path cannot be recovered from the id without the key.
6. A recorder whose directory is unwritable, full or corrupt returns without error to its caller.

**Files.**
- May touch: `crates/vepo-core/src/events.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-core/examples/events_bench.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-core/src/events.rs, crates/vepo-core/examples/events_bench.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events`; `cargo run --release -p vepo-core --example events_bench`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Privacy boundary (what leaves process memory). Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-07

**Stop if.** The chosen design needs a new crate (then `Cargo.toml` and `Cargo.lock` change: widen the item first). Neither design meets the 1 ms budget of dog-13.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
