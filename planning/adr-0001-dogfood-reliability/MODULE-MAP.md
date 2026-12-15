# Module map: ADR 0001 (local metrics for vepo)

Revision 3, written against `main` at `fac12cc`. Existing paths were checked with `git cat-file -e origin/main:<path>`. Code is cited by function name; `main` took twelve pull requests on the day this was written, so line numbers are not given.

Marks: **[checked]** read in the code while writing this plan. **[review]** taken from the two review comments on pull request #2; the second review re-verified the first's claims at `e0d2e0c` and corrected three, which are applied here.

## 1. Where things are recorded from

Events come from four kinds of process. This table is why the producers are split the way they are.

| Process | Entry point | What it will record |
| --- | --- | --- |
| CLI (`vepo <cmd>`) | `main()` in `crates/vepo-cli/src/main.rs`: `enum Cmd` with nested enums for `lease` and `slot`, one `match`, a `HelpAll` arm, and 13 direct `process::exit` calls [checked] | `command`; `run` and `save` for ordinary runs; `run` for leased runs |
| Lease daemon | the daemon loop in `crates/vepo-cli/src/lease.rs`; saves happen in the `do_checkpoint` closure [checked] | `save` for checkpoint, autosave, sync, end; a daily `storage` sample |
| `vepo open`, `vepo mount` | the poll loop in `main.rs`; the watcher loop in `crates/vepo-cli/src/mount.rs` [checked] | `save` |
| MCP server (`vepo mcp`) | request dispatch in `crates/vepo-mcp/src/lib.rs`; 21 tools [checked] | `mcp_tool`; `run` (and `save` when unleased) for `vepo_run` |

## 2. The four places a Slot's files are saved into a Delta

| Publisher | Where | Reached by |
| --- | --- | --- |
| Ordinary run | `run_in_virtual_checkout` in `crates/vepo-project/src/lib.rs`; returns `RunOutcome` (`cold_ms`, `mount_ms`, lifted and ignored files). It builds the outcome before unmount and returns errors without it [review] | `vepo run` and MCP `vepo_run` when no lease is used; `verify` and `queue` with capture off |
| Lease daemon | `do_checkpoint` in `lease.rs` | explicit `checkpoint`; **autosave** every `VEPO_LEASE_AUTOSAVE_SECS` (default 15) [checked]; CLI `slot sync` (the wire `sync` is inbound only) [review]; `lease end`; `slot remove`; MCP reads that checkpoint a live lease [review]; leased runs |
| `vepo open` | poll loop in `main.rs` | editor saves, per poll |
| Live mount | watcher loop in `mount.rs` | watcher batches |

**Leased runs** execute the child in the client and save in the daemon: CLI `try_run_in_lease` (`lease.rs`), MCP `try_mcp_run_in_lease` (`crates/vepo-mcp/src/lib.rs`) [checked]. The daemon never sees the child's start and end. This is why the client writes the `run` event and the daemon writes the `save`.

## 3. Other things the items rely on

| Subject | Where | Notes |
| --- | --- | --- |
| Version string | `#[command(version)]` on the `Cli` struct in `main.rs`; `CARGO_PKG_VERSION` is also used for the runtime manifest and MCP `serverInfo` [checked] | No build script exists in `crates/vepo-cli` |
| Lease wire | `LeaseReq { op, capture, rg_req }`, `LeaseResp { ok, error, … }` in `lease.rs`, one JSON line each way; `LeaseMeta` holds the daemon's pid and Slot [checked]. Client helpers in `crates/vepo-project/src/lease_client.rs` | Both structs use `#[serde(default)]`, so an added optional field is ignored by an older peer; dog-14 proves it with an old binary rather than assuming it |
| Lifting tiers | `OpTier` in `crates/vepo-core/src/types.rs`; lifters in `crates/vepo-lift/src/` (`ts_lift.rs` shared by several languages, `vue_lift.rs` with structural and line results, Ruby and ERB added on 2026-12-14, `hunk_lift.rs` as the line fallback) [checked: files; review: Vue] | dog-12's tests read the lifter's actual tier; they do not assume one |
| Errors | `ProjectError` (`vepo-project`), `StoreError` (`vepo-core`), `anyhow` at the CLI | Categories come from these types, not from message text |
| Store | `crates/vepo-core/src/store.rs` (SQLite at `.vepo/vepo.db`), `cas.rs` (`.vepo/objects`). `vepo gc` in the `Cmd::Gc` arm computes pruned counts and bytes freed [checked] | No per-store identity exists; dog-07 adds `.vepo/store-id` |
| Config | `VepoConfig::load` reads `vepo.toml` per repository; on a parse error it warns and returns defaults [review] | Not used for the recording switch. No user-level config exists |
| MCP tool test | `cli_mcp_stdio_roundtrip` in `crates/vepo-cli/tests/e2e.rs` asserts the tool list has 21 entries, not their names [review] | dog-27 strengthens it to exact names |
| Dependencies of `vepo-core` | `blake3`, `chrono`, `libc`, `memmap2`, `rusqlite` (bundled), `serde`, `serde_json`, `thiserror`, `toml`, `zstd`, `similar`; `tempfile` is dev-only [checked] | Keyed BLAKE3 is available. OS randomness must come from one of these (`libc`), or dog-07 stops |
| Performance scripts | `scripts/perf_gate.py` (targets in `docs/PERFORMANCE_TARGETS.md`; builds its own fixture), `scripts/run_overhead.py` (lease dispatch timing, added 2026-12-14) [checked] | Neither runs in CI |
| CI | `.github/workflows/ci.yml`: fmt, Clippy, `cargo test --workspace` on Linux and macOS | Not changed by this ADR |

## 4. Boundaries

- **Crate direction:** `vepo-core` ← `vepo-lift` ← `vepo-direct` ← `vepo-git` and `vepo-project` ← `vepo-mcp` ← `vepo-cli`. The event types, store, stats model and notes live in `vepo-core` so the daemon, MCP and the CLI share them. `BuildId` is set by the binary and read from `vepo-core`.
- **`vepo-mcp` is a library** started by `vepo mcp`; it has no build identity of its own.
- **Three defects on `main`** found by the reviews are being fixed in a separate pull request: `vepo open` and `vepo mount` create blobs outside the publication lock; `vepo open` ignores a failed `cas_ref`; MCP's leased run checkpoints with `capture` false. dog-14 and dog-16 touch the same code and rebase on that fix.
- **`main.rs` is the queue:** 11 of 28 items touch it.

## 5. Test commands

| What | Command |
| --- | --- |
| Static | `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings` |
| Everything | `cargo test --workspace` (needs `rg`) |
| One suite | `cargo test -p vepo-cli --test <e2e\|agent_contract\|lifecycle_chaos\|chaos_simulator\|qa_pipelines\|real_dev_simulation\|rg_shim_parity\|webapp_serve>` |
| Performance | `cargo build --release && python3 scripts/perf_gate.py` (local) |
