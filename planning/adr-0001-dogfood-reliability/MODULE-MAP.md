# Module map: ADR 0001 (dogfooding and reliability)

Revision 2, against `main` at `e0d2e0c`. Rewritten after the review of revision 1, which found the save paths miscounted. Existing paths were checked with `git cat-file -e origin/main:<path>`; files this ADR will add are named as new in each item, not here. Code is cited by function name; line numbers drift (three pull requests merged while revision 1 was in review).

Marks: **[checked]** read in the code at `e0d2e0c` while writing this revision. **[review]** taken from the reviewer's comment on pull request #2 and not re-read.

## 1. Who publishes a Slot's files into a Delta

Four publishers. Each lifts files and moves a named ref.

| Publisher | Where | Publishes with | Reached by |
| --- | --- | --- | --- |
| Ordinary run | `run_in_virtual_checkout` in `crates/vepo-project/src/lib.rs` | `put_delta` then a ref update, with `acquire_pub_lock` held from the lift [checked] | `vepo run` with no usable lease; MCP `vepo_run` with no lease; `vepo verify` and `queue` call it with capture off [review] |
| Lease daemon | the `do_checkpoint` closure in `crates/vepo-cli/src/lease.rs` | `put_delta_and_cas_ref` [review] | explicit `checkpoint` request; **autosave** every `VEPO_LEASE_AUTOSAVE_SECS` (default 15) [checked]; `sync`; lease `end`; `vepo slot rm`; MCP reads that checkpoint first [review]; **leased runs** (next table) |
| `vepo open` | the poll loop in `crates/vepo-cli/src/main.rs` | `put_delta`, then `cas_ref` whose result is discarded [checked] | editor saves, once per poll |
| Live mount | the watcher loop in `crates/vepo-cli/src/mount.rs` | `put_delta_and_cas_ref` [checked] | watcher batches (15 ms drain window [review]) |

**Leased runs never reach the first publisher.** Both are what daily clients use:

| Client | Function | What it does |
| --- | --- | --- |
| CLI `vepo run` | `try_run_in_lease` in `lease.rs`, tried first when the backend is `auto` or `mac-skeleton` and no special flags are set [checked] | runs in the live Slot, then asks the daemon to checkpoint |
| MCP `vepo_run` | `try_mcp_run_in_lease` in `crates/vepo-mcp/src/lib.rs` [checked] | the same; it sends `checkpoint` carrying the caller's `capture` value, and reports any failed reply as `lease checkpoint failed`, losing the reason [checked] |

Not Slot publishers (they write Deltas from explicit inputs, not from a directory): direct `edit`, `rm`, `mv` and batch edit (CLI and MCP), `compose`, `rebase`, `resolve`. `serve` and `try` project and unmount; `apply` writes the host checkout [review].

## 2. Other entry points

| Subsystem | Files | Notes |
| --- | --- | --- |
| CLI | `crates/vepo-cli/src/main.rs` (about 5,900 lines) | `enum Cmd`, one `match` in `main()`, nested enums for `lease` and `slot`, a `HelpAll` arm that lists commands, 13 direct `process::exit` calls [checked]. Modules `lease`, `mount`, `rg_shim`, `setup` are declared at the end of the file. |
| HEAD guard | `crates/vepo-project/src/slot_head.rs` | `check_slot_head`, `check_checkout_head`, `CaptureStamp`, `preserve_slot` (renames the checkout to `<pool>/.recovery-XXXX/worktree`; writes no record) [checked]. Merged in `0ed7a5e`. For the VM and remote backends the check sees local staging, not the guest [review]. |
| Preserve callers | `main.rs` (`vepo open`), `mount.rs` | `mount.rs` preserves only when the checkout has a Slot lock; the FSKit projector returns `slot_lock: None` [checked], so an FSKit mount is torn down without preserving [review]. |
| Lease protocol | `LeaseReq`, `LeaseResp`, `send_lease_req` in `lease.rs`; `crates/vepo-project/src/lease_client.rs` | One JSON line each way. No version, no build, no typed refusal. The orphan path sends `end` with capture, then again without, then removes the socket [checked]. |
| Store | `crates/vepo-core/src/store.rs` | `put_delta` (takes the publication lock itself, after the caller has lifted), `cas_ref` (updates an existing ref), `put_delta_and_cas_ref`, `put_delta_and_set_ref`; an `op_log` table behind `vepo op` and `vepo undo` [checked]. No create-only ref [review]. |
| GC | `gc_prune_unreferenced(_locked)` in `store.rs`; `sweep_unreferenced` in `crates/vepo-core/src/cas.rs`; the `Cmd::Gc` arm in `main.rs` | The store's dry run takes the exclusive lock and `BEGIN IMMEDIATE` [checked]; it skips blob marking and reports zero bytes [review]. Whether op-log targets are GC roots is not established [review]. |
| Slot pool | `crates/vepo-project/src/mac_skeleton.rs`, `linux_overlay.rs` | Pool under `$VEPO_SKELETON_DIR`, else `~/.vepo`, else `~/.cache/vepo/skeletons`, else a temp dir. A size sweep and a legacy non-Slot cleanup both delete directories [review]. Linux makes fresh upper and work directories per mount [review]. |
| Config | `VepoConfig::load` in `crates/vepo-core/src/config.rs` | Per repository (`vepo.toml`). On a parse error it warns and returns defaults [review]: unsuitable for a safety threshold. No user-level config exists. |
| MCP | `crates/vepo-mcp/src/lib.rs` | 21 tools; `cli_mcp_stdio_roundtrip` in `crates/vepo-cli/tests/e2e.rs` asserts the set [review]. `serverInfo` carries no build. A session is bound to one repository. |
| Setup | `crates/vepo-cli/src/setup.rs` | Writes agent integrations using `std::env::current_exe()` [checked], so an integration can pin a versioned path. |
| Lifting | `crates/vepo-lift/src/` | `ts_lift.rs` serves several languages; `vue_lift.rs` can produce both structural and line edits [review]; `hunk_lift.rs` is the line fallback. Tiers are `OpTier` in `crates/vepo-core/src/types.rs`. |
| Scripts | `scripts/perf_gate.py`, `bench.py`, `reliability_harness.py`, `dogfood_suite.py` | Not run by CI. `perf_gate.py` has no argument for an external workload [checked]. |
| CI | `.github/workflows/ci.yml` | fmt, Clippy, `cargo test --workspace` on Linux and macOS; a Linux isolation job. |

## 3. Boundaries and invariants

- **A guard on `run_in_virtual_checkout` alone protects neither the lease path nor the editors.** Coverage is a matrix of publisher × trigger (dog-14), not a list of `capture_writes` callers: the daemon's journal and lazy paths and the mount loop often do not call it [review].
- **Saves are incremental and frequent.** A threshold applied to one save is defeated by many small saves; the guard needs a window (dog-05).
- **Existing defects found while mapping**, each with an item: `vepo open` and `vepo mount` lift before the publication lock, so GC can sweep a blob about to be published, and `vepo open` ignores a failed `cas_ref` and reports success (dog-03); MCP's leased run sends a checkpoint when `capture` is false (dog-11).
- **Old daemons outlive an upgrade.** A lease started by yesterday's binary keeps autosaving with yesterday's rules until it is ended.
- **Crate direction:** `vepo-core` ← `vepo-lift` ← `vepo-direct` ← `vepo-git` and `vepo-project` (siblings) ← `vepo-mcp` ← `vepo-cli`. Anything the daemon, MCP or the recorder shares must live in `vepo-core` or `vepo-project`.
- **`main.rs` is the queue.** 27 of 62 items touch it; they are serialized.

## 4. Test commands

| What | Command |
| --- | --- |
| Static | `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings` |
| Everything | `cargo test --workspace` (needs `rg`) |
| One suite | `cargo test -p vepo-cli --test <e2e\|agent_contract\|lifecycle_chaos\|chaos_simulator\|qa_pipelines\|real_dev_simulation\|rg_shim_parity\|webapp_serve>` |
| Reliability replays | `python3 scripts/reliability_harness.py` (local) |
| Performance | `cargo build --release && python3 scripts/perf_gate.py` (local) |

## 5. Risk paths (ork RULES R2, R5, R6 mapped to this repository)

| Trigger | Where | Consequence |
| --- | --- | --- |
| Safety boundary | the guard, the window, the lease protocol and every publisher | Two reviews |
| Data-loss path | preserve, recovery records, restore, discard | Two reviews |
| Deletes data | `store.rs`, `cas.rs`, sweepers, event retention, automatic GC | Two reviews |
| Privacy boundary | every item that builds an event payload or stores user text | Two reviews |
| Install path | `scripts/dogfood-install.sh`, build identity, `setup.rs` | Two reviews |
| Mac proof before merge (R5) | installer; data-directory modes; FSKit; `mac_skeleton.rs`; free-space measurement | 9 items name a Mac run. There is no Mac agent for this repository: the owner runs them |
| Trust root | `.github/**` | No item touches it |
| Dependencies | `Cargo.lock` is in every item's Must not touch | An item that needs a crate stops |
| Off by default (R6) | automatic GC | Ships off. Event retention deletes its own files by default: decision 9 |
