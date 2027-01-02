# Vepo Interface Specification (v1.0-rc2 design, with implementation status)

> **What this document is.** The design target for the `vepo` CLI, the transparent workspace/hook layer and the MCP server (`vepo mcp`), at `schema_version: 1`: external contracts, schemas, exit codes and invariants. It is **not** a description of what the binary does today. Every item below carries an implementation status, checked against the binary built from `main` at `068ed0b` (`vepo 0.1.0`, 15 December 2026; first written against `15ebb92`, re-checked after #28, #30, #31, #32 and #33 merged) by reading the clap and MCP definitions, running `--help`, and probing in throwaway repositories. The statuses were checked again the same way against `d8bfccd` (31 December 2026, after #34 and #35 merged).
>
> **When this document and the binary disagree, the binary's `--help` describes current behaviour.** Items marked `planned` are design intent only.

### Status legend

| Status | Meaning |
|---|---|
| `implemented` | Present in the binary and behaves as written here (within what was checked). |
| `partial` | Present, but part of it is missing or behaves differently. The gap is stated next to it. |
| `planned` | Design intent only. The binary does not do this today. |

Appendix A lists every CLI command and flag named in this spec with its status, and the test `crates/vepo-cli/tests/spec_surface.rs` checks that table against the binary's `--help` in CI (see Appendix A). Section 10 lists the known defects that this document links to.

---

## 0. Release guarantees: do they hold today?

The design rests on five guarantees. **As of `d8bfccd`, none of them is established for the binary as a whole.** The table says how far each one holds, which tests back it, and which known defects violate it. "No test" means no automated test exercises the guarantee.

| # | Guarantee | Holds today? | Tests that back part of it | Known violations |
|---|---|---|---|---|
| 1 | **No acknowledged user work can disappear.** | **Not established.** Holds for edits made through `vepo edit`/`mv`/`rm` (recorded immediately; `vepo undo` and `vepo op log` recover ref moves), for source edits captured from Slots, and (since #31) for gitignored local files on `slot remove` (moved to a reported recovery folder) and for `drop` with an open Slot (refused, or saved to `recovered/<delta>-<time>` with `--force`). Since #29 it holds for the User Primary Workspace (`vepo switch`): outgoing work is saved into the outgoing line only, an interrupted or refused switch quarantines rather than guesses, and only `workspace recover --as <new-ref>` proceeds from a quarantined workspace. Since #34 a Slot whose staged Git entries differ from its working files is not released (`slot remove` refuses unless `--discard-staged`), so they no longer reach the next task. | `e2e.rs`: `phase1_lca_sibling_revert_symmetry_and_selective_op_log_undo`, `lazy_slot_pins_untouched_trees_and_checkpoints_writes`, `slot_head_editor_exit_preserves_rejected_work`, `store_wal_survives_process_kill_and_gc_checkpoints_it`, `land_in_process_commit_guards_local_changes_and_preserves_disjoint_ones`; `local_file_safety.rs`: `slot_remove_keeps_ignored_local_files_in_a_reported_recovery_folder`, `drop_refuses_with_unsaved_slot_work_and_force_saves_it`, `rebase_refusal_explains_reopen_and_reopen_keeps_local_files`, `recovery_move_failure_keeps_the_slot_open_and_findable`, `gc_keeps_a_slot_marked_dirty`; `lifecycle_chaos.rs`; `chaos_simulator.rs`; `publication_race.rs` (editor saves racing `gc` and other writers). `workspace_switch.rs` (one test per switch defect, interruption, rebase, ref replacement and a randomized sequence test). `slot_index.rs`: `staged_diverging_from_worktree_refuses_until_discard_staged`. | none known open ([D13](#d13) fixed by #34) |
| 2 | **No incomplete search can establish absence.** | **Not established.** Neither CLI `grep` nor MCP `vepo_grep` reports `complete` or records assumptions. `vepo grep` exits `2` for patterns it cannot evaluate (invalid regex, newline patterns), and its results match `rg`/`git grep` in the parity tests. A result cut short by `--max` (default 100) prints one notice on `stderr`, `[vepo grep] truncated at <max> matches — pass a path filter or --max <N> for more`; with `--def` it reads `<max> matches of <total>`. | `e2e.rs`: `grep_rejects_newline_patterns_instead_of_reporting_no_matches`, `grep_reads_pinned_files_despite_dirty_host`; `rg_shim_parity.rs`: `rg_shim_byte_for_byte_parity_including_live_dirty_overlay_and_fallbacks`; `vepo-direct` unit tests `grep_with_options_parallel_fallback_parity_and_sorted_output`, `vtr5_bigram_bloom_prefilter_parity_and_fast_prune`. No test for completeness reporting (not implemented). | none known; the guarantee is unimplemented rather than violated |
| 3 | **No unverified tree can be published as verified.** | Fresh read-only inline checks only. Earlier verdicts cannot authorize publication. | `verification_boundary/strict.rs`, `publication_race/verified.rs` | No reusable verdicts |
| 4 | **No ordinary agent workflow requires awareness of `vepo` to remain correct.** | **Partly.** Holds for the tested Claude Code and Codex hook/shim paths (an agent edits in a Slot with ordinary tools, and edits are captured). Since #31, `land` previews new files and asks before committing ones only captured from disk, and Git commit messages made in a Slot reach the landed commit. Since #35 a Slot's Git directory is private (no symlinks into the host `.git`; host objects are reached through `objects/info/alternates`), so `git config` in a Slot no longer changes the host's config. Whether Claude Code's `WorktreeCreate` validation, which was reported to reject the old layout, now accepts a Slot was not re-tested here. Since #34 a Slot with staged entries that differ from its working files is not released. Still does not hold where Git inside a Slot disagrees with vepo: the Slot's `HEAD` is detached, so Git does not show the Delta as a branch. | `agent_contract.rs`: `claude_hooks_and_non_head_base_contract`, `codex_shim_zero_knowledge_agent_contract`; `rg_shim_parity.rs`; `capture_off_isolation.rs`; `local_file_safety.rs`: `land_previews_and_requires_consent_for_captured_new_files`, `git_commit_messages_made_in_a_slot_reach_the_landed_commit`; `slot_index.rs`: `staged_diverging_from_worktree_refuses_until_discard_staged`; `vepo-project` unit test `slot_git_status_is_clean_with_symbolic_branch_and_readable_pool_name` (private Slot Git directory, host config untouched). | [D10](#d10) (branch display). [D11](#d11), [D13](#d13) and [D14](#d14) are fixed. |
| 5 | **Every claimed performance advantage is measurable through observable, equivalent outcomes.** | **No.** Benchmark harnesses exist (`scripts/`, `docs/BENCHMARKS.md`), but no proof-grade run of the published comparison exists for the current binary, and some published numbers are known to be wrong or stale (see `docs/RELEASE_EVIDENCE.md` and the project's evidence review). | No test. `scripts/test_bench_tiers.py` and `scripts/test_bench_guard.py` test the harness, not the claims. | evidence corrections pending (not a code defect) |

---

## 1. Conceptual Model & Vocabulary

`vepo` separates **lines of work** (`Ref` → immutable `Delta`) from **execution directories** (`Workspace`). Users and agents work with refs and ordinary tools (`git`, `rg`, editors, test runners); workspaces are managed automatically.

> **Status today:** the binary calls a line of work a *Delta* (a named ref in the store) and an execution directory a *Slot* (`vepo slot create`, `vepo run`, `vepo mount`, `vepo try`, `vepo serve`). The User Primary Workspace exists (`vepo switch`); its defects [D1](#d1)–[D4](#d4), [D11](#d11) and [D12](#d12) are fixed by #29. The two Slot defects reported later ([D13](#d13), [D14](#d14)) are fixed by #34 and #35.

### 1.1 Core Entities

| Entity | Format | Mutability | Description | Status |
|---|---|---|---|---|
| **BaseCommit** | Git OID (40-hex SHA-1; SHA-256 repos unsupported in v1.0, see §7) | Immutable | The Git commit a Delta is anchored to. | `partial`: anchoring works; the SHA-256 refusal in §7 is not implemented. |
| **Delta** | `delta_id` (`d_<blake3>`, 64-hex; unambiguous ≥8-char prefix accepted on input) | Immutable | Content-addressed DAG node: parent `delta_id`s, `base_oid`, projected `tree_oid`, unresolved `conflicts[]` (if any), and ordered operations. | `partial`: ids are bare 64-hex blake3 (no `d_` prefix); no `tree_oid` is stored. A prefix needs at least 8 hex digits: a shorter one that matches a Delta is reported as not found with `a Delta ID prefix needs at least 8 hex digits` (a Git revision of that spelling still resolves in read commands). A prefix shared by several Deltas fails with `AMBIGUOUS_TARGET: Delta ID prefix ... matches N Deltas (<candidates>); use a longer prefix` and exit `2` in every command; it is never resolved to a Git revision. An exact ref name always wins over a prefix. |
| **Ref** | Valid Git ref name under `refs/vepo/<ref>` (`git check-ref-format`; no D/F collisions like `feat` + `feat/sub`; cannot start with `d_` followed by ≥8 hex chars) | Mutable | Named pointer to a `delta_id`. Mirrored read-only into Git as `refs/vepo/<ref>`. Metadata and workspace keys MUST preserve full ref identity without lossy `/` → `_` normalization. | `partial`: named refs exist. The Git mirror is **not** written (`sync_vepo_ref_mirror` in `vepo-git` is never called; `git for-each-ref refs/vepo` is empty after `new` and `edit`). `vepo new`, `vepo fork` and `vepo slot create` check a new name with `validate_ref_name` in `vepo-core` (`invalid delta name: ...`, exit `1`), as do drafts and `vepo mcp --integrate` plans. Refused: a name that is only 8 to 64 hex digits, with or without a `d_` prefix (reserved for Delta IDs); a leading `-`; a path segment that starts with `.` or ends with `.lock`; `@`; and the characters and sequences Git forbids. The check applies to new names only: a ref created by an earlier version keeps working under its name, in the CLI and in MCP tools. D/F collisions (`feat` + `feat/sub`) are still accepted. Tested in `history_refs.rs`. |
| **Workspace** | Managed POSIX directory path | Lifecycle-managed | Exclusive native directory bound via `.vepo-slot-meta`. Classes: **User Primary Workspace** (one per repo, switchable via `vepo switch`) and **Private Session Workspace** (one per concurrent agent/command, never retargeted by `vepo switch`). States: `active` \| `idle_clean` \| `crashed_dirty` \| `quarantined_dirty`. | `partial`: the User Primary Workspace reports `idle_clean`, `active` (unsaved work), `crashed_dirty` and `quarantined_dirty` (since #29). Private session directories are Slots, which use leases and do not report these four states. |
| **`.vepo-slot-meta`** | Managed file at workspace root | Managed | Identifies owning repo, workspace ID, and bound ref/delta. Always excluded from Delta capture and Git status. | `implemented`: excluded from capture, and from `git status` in the User Primary Workspace since #29 (`/.vepo-slot-meta` in the repository's shared `info/exclude`). |
| **ObservedView** | `"workspace_disk"` \| `"bound_delta"` \| `"latest_ref"` | Per-call | Identifies which state a query or read observed (native disk with uncheckpointed edits, the workspace's bound immutable Delta, or the latest ref tip). | `planned`: the type exists in `vepo-core`; no CLI or MCP response reports it. |
| **Assumption** | `assumption_id` (`a_<blake3>`) | Immutable | Recorded exact query (`grep`, `context`, or explicit `read`) with `provenance`, `completeness`, `observed_view`, immutable `observed_state_digest`, scope, options, and line-offset-normalized result digest. | `partial`: storage and `vepo assumptions list/drop/ack` exist; nothing records an assumption. |
| **VerificationPolicy** | Named section `[verify.<name>]` in `vepo.toml` with immutable `policy_digest` | Repo config | Defines command(s), `mode` (`standard` \| `counterfactual`), minimum `evidence_level`, `history_sensitive` flag, and timeout/rerun rules. | `partial`: parsed and digested; used by `verify --policy` and `compare --policy`. `land --policy` is refused (exit `6`, see §2.2). Timeout and rerun rules are not applied by the CLI. |
| **Verdict** | `verdict_id` (`v_<blake3>`) | Immutable | Pinned execution evidence bound to `(candidate_delta_id, pinned_delta_ids[], pinned_tree_oid, pinned_base_oid, policy_digest, deps_fingerprint, env_fingerprint, evidence_level, runner_mutated_inputs)`. | `partial`: recorded by `vepo verify`. `pinned_tree_oid` is a synthetic `tree_<delta-id-prefix>` value, not a Git tree OID. |

### 1.2 Target Grammar & Scoped Resolution

> **Status today: `planned`.** Every CLI command takes its target as a required leading positional argument (`vepo grep <target> <pattern>`), resolved as a vepo ref, then a Delta id prefix, then a Git revision. There is no `-t/--target`, no `ref:`/`id:`/`git:` prefix, and no implicit target for CLI commands except `vepo check` (which reads `VEPO_DELTA`, `VEPO_TASK` or the leased Slot). The MCP server does resolve an omitted `delta` from an explicit argument, then the Slot marker, then `VEPO_DELTA`, then `VEPO_TASK` (read tools fall back to `HEAD`), and returns `TARGET_REQUIRED`/`IMMUTABLE_TARGET` messages for `vepo_drop` and write tools. The rules below are the design.

Commands distinguish **read targets** from **write targets**:

- **`ReadTarget` (`<ref> | <delta_id>`)**: Non-mutating commands (`read`, `grep`, `symbols`, `find-files`, `find-symbol`, `context`, `diff`, `log`, `history-query`, `verify`, `compare`, `compose`, `conflicts`, `export`, `run --no-capture`).
- **`WriteTarget` (`<ref>` only)**: Ref-mutating commands (`edit`, `batch-edit`, `mv`, `rm`, `undo`, `redo`, `rewind`, `resolve`, `restack`, `land`, `drop`, `run` with capture, and `switch` without `--detached`). Passing a bare `delta_id` exits `2` (`IMMUTABLE_TARGET`) with hint: `vepo new <ref> --from <delta_id>`. *(`partial`: `vepo rewind`, `vepo redo` and `vepo unrecord` given a Delta ID or prefix exit `2` with ``IMMUTABLE_TARGET: `<id>` is a Delta ID (<short id>), not a ref, so there is nothing to <rewind | redo | unrecord from>; name it first with `vepo fork <id> <ref>` `` and change nothing. Other CLI write commands do not use the code: `drop <id>` reports the ref as not found and `edit`/`rm`/`mv` fail with a store error, all exit `1`. MCP write tools return `IMMUTABLE_TARGET` text with `isError: true` for anything with Delta ID syntax (8 to 64 hex digits, optionally `d_`-prefixed) unless a ref of exactly that name exists.)*

#### Positional vs. Flag Disambiguation  (`planned`)
- Commands taking file paths or search patterns (`read`, `grep`, `symbols`, `find-files`, `find-symbol`, `context`, `edit`, `batch-edit`, `mv`, `rm`, `run`) take target via **`-t, --target <target>`** (never an optional leading positional arg, preventing ambiguity when refs contain `/`). *(Breaking change from pre-1.0 positional syntax; see §8.)*
- Commands without leading path arguments (`diff`, `log`, `undo`, `redo`, `rewind`, `land`, `export`, `restack`, `drop`, `switch`, `conflicts`) accept `[target]` positionally or via `-t, --target`.
- Flags accepting either a vepo target or Git revision (`--against`, `--onto`) support explicit prefixes **`ref:<name>`**, **`id:<delta_id>`**, and **`git:<rev>`**. Unprefixed values check vepo refs, then `delta_id` prefixes, then Git revisions; ambiguity exits `2` (`AMBIGUOUS_TARGET`).

#### Scoped Implicit Context (When Target Is Omitted)  (`planned` in the CLI; `partial` in MCP)
Resolved strictly from local, isolated context in this exact order:
1. Explicit CLI flag/argument (`-t/--target` or positional).
2. Workspace binding: `.vepo-slot-meta` in `cwd` or its nearest ancestor directory (works from any nested subdirectory).
3. Process environment: `VEPO_DELTA` (shell-scoped; isolated to the current process/subshell).
4. Unresolved: exit `2` (`TARGET_REQUIRED`) listing active refs.

> **Exception:** Destructive `vepo drop` / `vepo_drop` NEVER inherits an implicit target; `<ref>` is always required. *(`implemented`: `vepo drop` requires at least one target; MCP `vepo_drop` requires `delta`.)*
>
> **Normative concurrency rule:** `vepo` MUST NOT store a repo-wide mutable "current ref" pointer on disk. *(`implemented` as far as checked: the store keeps no such pointer. The User Primary Workspace records its own bound ref in workspace metadata, which is per-workspace.)*

---

## 2. Configuration, Fingerprints & Environment Reference

### 2.1 Configuration Files & Precedence

Precedence (highest to lowest): `CLI flags > env vars > .vepo/config.toml > ~/.config/vepo/config.toml > vepo.toml > defaults`. *(`implemented` for the keys that are read; see the per-key status below.)*

#### Tracked repository config: `vepo.toml` (at repo root)
```toml
schema_version = 1
default_base = "main"                  # implemented (VEPO_BASE overrides)
writable_deps = false                  # implemented
readonly_paths = []                    # implemented
sync_files = []                        # implemented
setup_cmd = "pnpm install --frozen-lockfile"  # implemented (a string; an array makes the whole file fail to parse)

[env]                                  # implemented (rendered into Slot environments)
NODE_ENV = "test"

[verify.default]                       # partial (see per-key notes)
mode = "standard"                      # standard | counterfactual  -- implemented
command = ["pytest", "-q"]             # implemented
min_evidence = "structured_test_ids"   # structured_test_ids | structured_counts | exit_code_only  -- parsed, reuse disabled
history_sensitive = false              # if true, Verdict reuse requires matching pinned_base_oid  -- parsed, reuse disabled
reruns_on_flaky = 1                    # planned: parsed, not applied
timeout_sec = 300                      # planned: parsed, not applied
```

The binary also reads keys this spec does not describe (`check_cmd`, `preview_cmd`, `backend`, `[services.*]`, `[remote]`, `[hooks] on_mount/on_teardown`, `sandbox`, `merge_fallback`, `[cache]` limits). `schema_version` is accepted and ignored. A malformed or unreadable `vepo.toml` stops `run`, `check`, `verify`, `compare`, `variant-group compare`, `queue`, `experiment`, `review`, `compute`, `live`, `serve` and `try` before execution (exit `1`). MCP tools `vepo_run`, `vepo_check`, `vepo_verify` and `vepo_live` report the same `INVALID_CONFIG` error. Diagnostics include the file path and, when available, the line number and dotted key.

Commands that use repository execution settings pass the validated snapshot to their workers. A missing file selects defaults. When inline verification during `land` encounters a malformed configuration at admission or at the final freshness check, it refuses publication (exit `6`). Other operations using permissive configuration loading warn on stderr and use defaults. `vepo init --detect` writes a starter file.

#### Local / user overrides: `.vepo/config.toml` or `~/.config/vepo/config.toml`
```toml
schema_version = 1

[workspace]
idle_ttl_sec = 1800                    # planned: parsed, not used
max_idle_workers = 4                   # planned: parsed, not used
max_idle_rss_mb = 512                  # planned: parsed, not used
max_aggregate_idle_rss_mb = 1536       # planned: parsed, not used
max_workspace_disk_mb = 4096           # planned: parsed, not used
index_prewarm = "interactive_only"     # always | interactive_only | never  -- implemented (Slot index pre-warm)

[hooks]
counterfactual_on_checkpoint = false   # planned: parsed, not used
max_advisory_bytes = 2048              # planned: parsed, not used
hook_timeout_ms = 5000                 # planned: parsed, not used
```

Only `[workspace]`, `[hooks]`, `default_base` and `backend` are read from these two files. A section given here replaces the whole section from `vepo.toml`.

### 2.2 Verification Input Identity & Reuse Eligibility

> **Current behavior.** Stored verdicts are diagnostic. The only supported verification gate is a fresh inline check with both `--require-verified` and `--verify-cmd`. Legacy verdicts, named policies, counterfactual results and queued publication cannot authorize a commit.

In the proposed design a `Verdict` may be reused for `--require-verified` ONLY when **all** of the following match:
1. **`policy_digest`**: Immutable SHA-256 of `(command, mode, min_evidence, history_sensitive, timeout_sec, runner_config)` — changing a policy's command or `min_evidence` automatically invalidates older verdicts. *(`partial`: the digest is blake3, not SHA-256.)*
2. **`pinned_tree_oid`**: Exact equality with `commit_tree_oid` being published.
3. **`pinned_base_oid`**: Must match destination `HEAD` when `history_sensitive = true` (or when `base_oid` changed and equivalence is unknown).
4. **`deps_fingerprint`**: Hash of all root **and nested workspace** lockfiles/manifests (`Cargo.lock`, `Cargo.toml`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `package-lock.json`, `yarn.lock`, `package.json`, `pyproject.toml`, `uv.lock`, `go.sum`, `Gemfile.lock`, etc.), `setup_cmd`, `writable_deps`, and installed dependency-tree digest when dependencies are mutable. If installed dependencies were mutated out-of-band (`deps_mutable_dirty: true`), equivalence is **unknown** and reuse is refused.
5. **`env_fingerprint`**: Hash of declared `[env]` entries in `vepo.toml`, `OS`/`ARCH`, and detected toolchain versions for the command. Explicitly **excludes** volatile shell variables (`PWD`, `OLDPWD`, `SHLVL`, `TERM`, `VEPO_DELTA`, `TMPDIR`, `SSH_AUTH_SOCK`).
6. **`runner_mutated_inputs == false`**: If the test runner modified tracked source or test files during verification, the verdict is ineligible for reuse.
7. **Evidence eligibility:** `evidence_level` MUST meet or exceed the policy's `min_evidence`. Passing `--verdict <verdict_id>` selects which verdict to validate—it NEVER bypasses validity requirements (1)–(7).

### 2.3 Environment Variables

| Variable | Scope | Effect | Status |
|---|---|---|---|
| `VEPO_DELTA` | Process | Scoped default target when outside a bound workspace and no explicit target is passed. | `partial`: read by `vepo check` and by MCP tools (both fall back to `VEPO_TASK`); set inside Slots. Other CLI commands ignore it. |
| `VEPO_REPO` | Process | Explicit repository root override (same as `--repo`). | `planned` |
| `VEPO_BASE` | Process | Default base Git revision override for `vepo new`. | `implemented` (overrides `default_base`) |
| `VEPO_DATA_DIR` | Process | Override local store/workspace root directory. | `partial`: overrides the stats/events data directory, not the `.vepo/` store or the Slot pool. |
| `VEPO_EVENTS=off` | Process | Disables local `vepo stats` telemetry event recording. | `implemented` |
| `VEPO_NO_HOOKS=1` / `VEPO_NO_SHIM=1` | Process | Disables `vepo` harness hooks and shims for the current process. | `partial`: `VEPO_NO_SHIM=1` is honoured by the `rg` shim and the `codex` shim; `VEPO_NO_HOOKS=1` only by the `rg` shim. Hooks themselves do not check `VEPO_NO_HOOKS`. |
| `VEPO_NO_RG_SHIM=1` | Process | Forces transparent `rg` shim to exec native `rg` directly. | `implemented` |

---

## 3. CLI Reference

### 3.1 Global Flags & Output Stream Rules

| Flag | Description | Status |
|---|---|---|
| `--json` | Machine-readable JSON output with `"schema_version": 1`. | `partial`: a per-command flag on some commands (`status`, `land`, `verify`, `compare`, `queue`, `export`, `conflicts`, `logs`, `history-query`, `gc`, `stats`, `doctor`, `switch`, `workspace list`, `read`, `syntax`, `op log`, `assumptions list`, `slot ...`), not global. Only some payloads carry `schema_version`. |
| `--repo <path>` | Explicit repository root. | `implemented` as `-C, --repo <path>` (global). |
| `-q, --quiet` | Suppress non-essential diagnostics. | `planned` |
| `--no-color` | Disable ANSI formatting. | `planned` |

**JSON stream contract** *(`planned`; today errors are plain text `Error: ...` on `stderr`, and no command emits `ErrorEnvelope`)*:
- Commands with a structured domain outcome (`0` OK, `3` CONFLICT on `compose`/`restack`/`switch`, `5` INCONCLUSIVE on `verify`/`compare`/`queue`, `6` VERIFY_FAILED on `verify`/`compare`/`queue`, `8` PARTIAL on `queue`) emit their **domain JSON object on `stdout`** when `--json` is set. *(`partial`: `verify --json` emits its Verdict/CounterfactualMatrix on `stdout`; the exit codes differ, see §3.2.)*
- `vepo grep --json` emits `GrepResult` on **`stdout`** for both exit `0` (matches) and exit `1` (0 matches); exit `2` emits `ErrorEnvelope` on `stderr`. *(`planned`: `grep` has no `--json`.)*
- `vepo run --json` emits `RunResult` on **`stdout`** for *any* child exit code (`0`–`255`, including `125` — distinguished by `RunResult.child_exit_code` vs. `ErrorEnvelope` on `stderr` when `vepo` itself fails with exit `125`). *(`planned`: `run` has no `--json`; `--manifest <path>` writes a runtime manifest.)*
- All other non-zero errors (`1`, `2`, `4`, `7`, `125`, or `3`/`5` on commands without a domain payload) emit `ErrorEnvelope` on **`stderr`**. *(`planned`)*

### 3.2 Exit Codes

> **Status today:** any error without a dedicated exit path exits `1`, including errors whose message starts with a code this table assigns to `2` or `7` (`POLICY_REQUIRED`, `UNRESOLVED_CONFLICTS`, `UNKNOWN_REF`, `LOCK_BUSY`, `STALE_READ` from `edit`, and `DIRTY_WORKSPACE` from `switch`). Exceptions are listed per row. `NEW_FILES_UNCONFIRMED` (from `land`) and `INVALID_CONFIG` (an unusable `vepo.toml`, §2.1), neither in this table's design, exit `1`. Inline verification failures during `land` exit `6`, including configuration errors. Clap usage errors exit `2`.

| Code | Name | Meaning | Status |
|---:|---|---|---|
| `0` | `OK` | Operation succeeded (and verification passed, if applicable). | `implemented` |
| `1` | `ERROR` | Fatal/unexpected runtime, I/O, or capture failure (`CAPTURE_FAILED`, `NOT_INITIALIZED`, `INTERNAL_ERROR`). | `implemented` (and used for most other errors too) |
| `2` | `USAGE` | Invalid arguments, `TARGET_REQUIRED`, `IMMUTABLE_TARGET`, `AMBIGUOUS_TARGET`, `UNKNOWN_REF`, `REF_EXISTS`, `BASE_MISMATCH`, `POLICY_REQUIRED`, `UNRESOLVED_CONFLICTS`. | `partial`: clap usage errors (including an unknown `verify --mode` or `logs --stream` value), invalid `grep` patterns, `compose --fail-on-conflict` with conflicts, `run` on a conflicted Delta, removed `queue` flags `--land`, `--delete` and `--message`, `AMBIGUOUS_TARGET` from every command, and `IMMUTABLE_TARGET` from `rewind`, `redo`, `unrecord` and guarded `rebase`. The other named codes exit `1`. |
| `3` | `CONFLICT` | Semantic or textual merge conflict; state preserved for resolution. | `partial`: `compose` with conflicts exits `0` (or `2` with `--fail-on-conflict`). Ordinary `rebase` saves conflicts and exits `0`. `queue --strict` partial refusal exits `3`. |
| `4` | `STALE` | Optimistic CAS mismatch (`STALE_READ`, `STALE_DELTA`, `HEAD_MOVED`, `BRANCH_MOVED`). | `partial`: `land --expected-head`/`--expected-branch` mismatch and a lost publication race exit `4` after a `[vepo land] ...; nothing was landed` line on `stderr` that gives the reason, without the code name. `vepo edit` with a failed `--expected-delta-id`/`--expected-digest` prints `STALE_READ: ...` and exits `1`. `rebase` with a stale `--expected-delta-id` also exits `1`. MCP edit tools return `STALE_READ` in `structuredContent.code` and keep the text error. |
| `5` | `INCONCLUSIVE` | Verification could not determine pass/fail (0 tests / skipped / setup or compile error / opaque runner / flaky). | `partial`: `verify --mode counterfactual` only. |
| `6` | `VERIFY_FAILED` | Verification ran cleanly and failed (`not_reproduced`, `still_failing`, `ablation_passed`, failed `standard`/`compare`/`queue` check). | `partial`: `verify --mode counterfactual` and publication refusals. The diagnostic `VERIFIED_LAND_UNAVAILABLE` means the gate is unavailable even if the command passed. Standard `verify` passes the command's exit code through; `compare` always exits `0`; `queue` with nothing accepted exits `1`. |
| `7` | `RETRYABLE` | Transient/contention condition (`LOCK_BUSY`, `DIRTY_WORKSPACE`, `TIMEOUT`, `CANCELLED`). | `partial`: `drop` refusing a Delta whose open Slot holds unsaved (or unverifiable) work exits `7` (`DIRTY_WORKSPACE`, since #31); `drop` and `rebase` refusing a line the User Primary Workspace holds unsaved work for exit `7` (since #29); `land` on the CAS path (`--expected-*`) with a dirty host exits `7`. Other `DIRTY_WORKSPACE`/`LOCK_BUSY` errors exit `1`. |
| `8` | `PARTIAL` | Partial subset accepted (`vepo queue` best-effort or `--strict` partial refusal; see §3.6 outcome table). | `planned` |
| `125` | `RUN_INFRA_ERROR` | `vepo run` failed in `vepo` itself before/after child execution (mirrors `docker run` / `timeout`). | `planned`: `vepo run` infrastructure errors exit `1`. |

> **Command-specific overrides:**
> - **`vepo grep`**: `0` = ≥1 match, `1` = 0 matches, `2` = error (matches `rg` / `git grep`). If `complete == false` and 0 matches were found, plain CLI MUST print an explicit warning to `stderr` (`[vepo] warning: search incomplete (<reason>); absence not proven`). *(`partial`: the `0`/`1`/`2` codes are implemented; there is no completeness flag or warning.)*
> - **`vepo run`**: Passes through the child process's exit code verbatim; `vepo` infrastructure/usage errors exit `125` (with `ErrorEnvelope` on `stderr` under `--json`). *(`partial`: child exit codes pass through, including `127` for a missing command; infrastructure errors exit `1`.)*

---

### 3.3 Lifecycle & Workspace Commands

#### `vepo init`  (`implemented`)
Opts the current checkout into `vepo`. Creates `.vepo/` without modifying host `HEAD` or tracked files. *(Adds `.vepo/` to `.git/info/exclude`. `--detect` writes a starter `vepo.toml`.)*

The store belongs to one checkout, not to the Git repository. In a linked Git worktree (`git worktree add`) with no store whose main checkout has one, every command that opens the store fails (exit `1`) with ``vepo not initialized at <worktree>: this is a linked Git worktree of <main>, and the vepo store is in that checkout. To use that store, rerun as `vepo -C <main> <command>` (commands then use that checkout's HEAD and files, not this worktree's). For a separate store here that shares no Deltas with it, run `vepo init` `` and never reads or writes the main checkout's store. `vepo doctor` prints a line naming the main checkout. `vepo slot create` (including `--from-hook`) creates a separate store in the worktree and says so on `stderr`; MCP write tools create one too, and `vepo_delta_list` and `vepo_status` return a `note` naming the main checkout while the worktree has none. A main checkout, a Slot, a submodule and a worktree of a bare repository keep ``vepo not initialized at <dir> (run `vepo init`)``. *(`implemented`: `linked_worktree.rs`.)*

#### `vepo new <ref> [--base <git-rev>] [--json] [--from <read_target>] [--reuse] [--switch]`  (`partial`)
Creates `<ref>` without materializing a directory (checkout-free). *(`implemented` with `--base`; `--force` replaces an existing ref.)*
- `--json` returns `name`, the full `delta_id` and the stored `base_oid` (a Git commit ID or `UNBORN` for a branch without a commit) as created, even if another writer advances the ref before the response arrives. Pass `delta_id` directly to `vepo fork` or `vepo edit` as `--expected-delta-id` without a second lookup.
- `--from <read_target>`: Static fork—creates an independent ref whose initial `delta_id` equals `<read_target>`. *(`planned` as a flag; `vepo fork <from> <to>` does this today.)*
- If `<ref>` already exists: exits `2` (`REF_EXISTS`) unless `--reuse` is passed with no conflicting `--base`/`--from`; passing `--reuse` with a contradictory `--base` MUST exit `2` (`BASE_MISMATCH`). *(`partial`: an existing ref is refused with exit `1`; `--reuse` and `--switch` are `planned`.)*

Creation of a new name checks absence in the same transaction that binds the ref and records history. This applies to `new`, `fork`, MCP Delta creation, `split --into`, new Slot refs, workspace rescue and detached saves. Explicit force still permits replacement. A switch or Slot creation that initially finds an existing task may open it. If another creator wins after the command selected a free name, the losing command refuses. If a switch already saved outgoing edits, preserve the directory and use the reported workspace recovery command.

#### `vepo fork <from> --expected-delta-id <full-id> --variants <file|-> [--json]`  (`implemented`)

Use `--variants` to try independent edits to the same conflict-free source with a pinned Git commit. Supply a strict JSON array in a file or pass `-` to read stdin. Each object has a fresh `name` and an `edits` array in the format of `vepo edit --batch`. Edits within one variant run in order. Each variant starts from the original source revision.

For example, if `config.py` contains `batch_size = 32`, compare two replacements using the full `delta_id` from `vepo read base config.py --json` as `$source_id`.

```sh
vepo fork base --expected-delta-id "$source_id" --variants - --json <<'JSON'
[
  {"name":"small","edits":[{"path":"config.py","replace":"batch_size = 32","with":"batch_size = 16"}]},
  {"name":"large","edits":[{"path":"config.py","replace":"batch_size = 32","with":"batch_size = 64"}]}
]
JSON
```

The source guard is required. Omit positional destinations and `--force`. Vepo creates all the names atomically. A stale source, occupied name or failed edit leaves every destination unchanged.

The JSON receipt contains `from`, the full source `delta_id` and a `variants` array in request order. Each entry has a `name` and the full `delta_id` of that edited child. Use the child IDs to compare the saved results even if a name moves.

#### Retain alternatives before choosing active refs

Add `--retain-group` to the guarded `fork --variants` command to store a set of choices without claiming their names. The JSON receipt gives the full `group` ID, the source `from`, the parent `delta_id`, and the number of choices in `count`. Each group pins its parent until explicitly dropped. Repeating the request can create a new group. Recover a missing receipt with `vepo variant-group list --json`.

- `vepo variant-group list [--limit N] [--after GROUP] --json` orders groups by full ID. It returns up to 100 groups by default, with a limit from 1 to 1,000. Pass a non-null `next_after` to continue. A final page may be empty.
- `vepo variant-group show GROUP --json` returns the parent ID and the ordered `variants` array. Use the full group ID for all operations. Retained child IDs become available to ordinary commands on promotion.
- `vepo variant-group read GROUP small config.py` prints the retained file before promotion. Add `--json` for the child ID, UTF-8 content and executable bit. A ref with the same name has no effect on the result.
- `vepo variant-group read-batch GROUP --name small --name large config.py lib.py` reads both paths from both choices without creating refs. Use each name once. The JSON response adds `group`, `parent_delta_id` and `names` to the `read-batch` format below. Match `names` to `revisions` by position in request order. The same file restrictions and limits apply. An unknown name fails the entire request.
- `vepo variant-group compare GROUP --name small --name large -- python3 -m unittest` runs an explicit trusted command on the selected choices before promotion. Supply each name once. The JSON response includes `group`, `parent_delta_id`, the requested `names`, the ordinary `comparison` result and execution `stats`. Inspect the candidate results to decide which to promote. A completed comparison is diagnostic only. It creates no refs and grants no publication approval.
- `vepo variant-group promote GROUP --from base --expected-delta-id "$source_id" small large --json` creates the selected refs together. Supply the original source ref to reject intervening source changes. Supplying its immutable ID instead checks that specific parent. If one choice's name is occupied, promote that choice alone with `--as FRESH` to keep the original child ID under a new name.
- `vepo variant-group drop GROUP` releases the group and parent pin. This discards unpromoted choices. Already promoted refs and their history survive.

Groups accept up to 4,096 uniquely named choices on one conflict-free parent. Each page of up to 512 choices is limited to 16 MiB of uncompressed data. Use ordinary variants for changes that introduce new binary blobs. Group retention and promotion do not verify or publish changes.

#### Retain, inspect and promote choices over MCP

Use `vepo_variant_group` to prepare choices without claiming names, inspect them and promote only the selected ones. Pass only the fields for the selected action. Omit unused optional fields. Replace the ID placeholders with full 64-character lowercase hexadecimal IDs. Vepo checks the 1 MiB compact JSON receipt limit before writing a group or promoting choices.

**Retain.** Supply the source in `from`, its current full Delta ID in `expected_delta_id` and 1 to 4,096 choices in `variants`. Each choice starts from the same parent. In each edit, supply `path` and either `content` or a literal `replace` and `with` pair. Set `all` for repeated replacements. Either form accepts `expected_digest`.

```json
{
  "action": "retain",
  "from": "base",
  "expected_delta_id": "<parent-id>",
  "variants": [
    {"name":"small","edits":[{"path":"config.py","replace":"batch_size = 32","with":"batch_size = 16"}]},
    {"name":"large","edits":[{"path":"config.py","replace":"batch_size = 32","with":"batch_size = 64"}]}
  ]
}
```

Save the receipt's `group`, `from`, parent `delta_id` and `count`. If the response is lost, inspect existing groups before retrying. A repeated request can retain another group.

**Inspect.** These actions are read-only.

1. Call `{"action":"list"}` to get `groups` with each group ID and parent `delta_id`. The optional `limit` defaults to 100 and accepts 1 to 1,000. Pass a non-null `next_after` as `after` to continue.
2. Call `{"action":"show","group":"<group-id>"}` with an ID from the list. The result gives the group, its parent `delta_id` and ordered `variants` with names and child IDs.
3. Use `read_batch` to request the same files from several choices. Replace the example ID and names with the values from your group.

```json
{"action":"read_batch","group":"<group-id>","names":["small","large"],"paths":["config.py"]}
```

Both arrays must be nonempty. Use each name once. The result matches [the CLI batch preview](#retain-alternatives-before-choosing-active-refs), including `names` and `revisions` in request order. The MCP result must fit in 1 MiB of compact JSON before transport wrapping. Binary data counts at its JSON size. If a file batch exceeds this limit, request fewer names or paths, or use the CLI for a larger file.

**Promote.** Send the group ID, the original source ref, the retained parent ID and 1 to 4,096 distinct choice names. For a single choice, an optional `destination` assigns a fresh ref name while preserving the child ID.

```json
{"action":"promote","group":"<group-id>","from":"base","expected_delta_id":"<parent-id>","names":["small"],"destination":"candidate"}
```

A moved source ref or an occupied destination prevents the entire promotion. The receipt gives `group`, `from`, parent `delta_id` and the ordered `variants` with destination names and child IDs. If the response is lost, compare the destination IDs with the retained choices before retrying. Promotion leaves the group and its parent pin intact. Release them explicitly with `vepo variant-group drop GROUP` in the CLI. MCP has no drop action for groups.

#### `vepo lease start <ref>` and `vepo slot create <ref>`

On macOS and Linux, a daemon must own the task lock before mounting a Slot. It retains that lock through teardown in addition to the physical directory lock. A competing start joins a matching live owner or refuses. A client must match the responding process to its record before returning the directory or releasing that owner. A timeout does not make a lease stale. Running older daemons can be joined. Avoid concurrent starts with older binaries that do not take the task lock. Leave the persistent `.owner` file in place even when no lease is running.

New native leases reserve an unused numbered directory. A running owner keeps its source, private detached Git repository, service environment and mutable Cargo and Go directories. The number is a scheduling resource and can recur. CLI and MCP leased commands use the daemon's environment. Explicit live configuration overlays can replace untouched tracked defaults. A projected edit or deletion takes precedence. Verification uses a different, immutable input policy.

Successful explicit release requires quiescence. The daemon inventories source independently of watcher delivery and index stat data, checks private refs and staging, captures or honors explicit discard, moves unsaved local files to recovery and compares directory identity and remaining contents before retiring the root. Distinct staged bytes require preservation or explicit discard. Branches, tags, stashes and populated submodules require user resolution. Keep externally valuable Git metadata separately. Late changes detected after shutdown starts can leave a dirty directory with no live daemon. A writer that reopens the same numeric path after release can reach its successor. Stop writers before release.

Old journals reopen the recorded root. Lazy Slots, one-shot capture jobs and the primary workspace have separate cleanup paths. Cross-owner inode, build artifact and mtime retention are outside the native lease contract.

For a captured leased run, CLI and MCP require a complete `sync_all` reply before starting the child and a matching checkpoint reply after any exit code. Current daemons reject a checkpoint for a different session or base before saving. Older daemons omit the session, so only visible directory, index and base changes can be detected. This check does not hold ownership throughout execution. Keep the lease open until the command returns. A failed checkpoint reports an error even if the command succeeded. Vepo does not rerun the command.

#### `vepo mount <ref>`, `vepo mount <ref> --switch <new-ref>` and `vepo unmount <ref>`

Use `--backend auto` or `--backend mac-skeleton` for a bidirectional editor mount. These mounts require native conditional file replacement and a recoverable directory. The live mount rejects `--backend mac-fskit` because the extension lacks these guarantees. This restriction applies only to bidirectional editor mounts.

Stop writers before switching or unmounting. Vepo checks file kind, executable mode, file bytes and link targets. Switching requires confirmation that the requested revision was applied. A timeout can leave the request pending. Inspect the mount before resuming edits. A failed save or teardown can leave a recovery directory or a dirty Slot. Preserve the reported location, including the mount markers, until unsaved work is accounted for.

`vepo mount <ref> --path <p>` requires an unused path. Vepo refuses existing files, directories and symlinks, including dangling links and links to Slots. Inside the mounts directory, the suffixes `.stop`, `.switch`, `.owner`, `.log`, `.pid` and `.recovery` are reserved for daemon control files. Link publication requires a filesystem that supports hard links to symlinks. Check for another active owner and recover any unsaved work before moving a stale link aside. Unmount leaves a replacement at the mount path alone. If a replacement races cleanup, inspect the reported recovery paths.

When a save changes between observation and capture, Vepo retries the unpublished batch up to four times. A persistent mismatch stops the mount and triggers recovery.

#### `vepo switch (<write_target> | --detached <delta_id>) [--create] [--save-as <ref>]`  (`partial`)
Manages and repoints the **User Primary Workspace**—a dedicated managed directory (e.g., `.vepo/workspaces/primary`), **never the host checkout**.

> **Status (since #29):** the command and all its flags exist, and it never touches the host checkout. A switch plans first (no writes), saves the outgoing work into the outgoing line only, then rewrites the directory and moves the private `HEAD` and index to the target's base, and finally checks that the directory equals the target view (`SWITCH_VERIFY_FAILED` and quarantine on mismatch). It refuses, changing nothing, when a path it would overwrite holds content it cannot attribute to the outgoing line (`UNATTRIBUTED_FILES`, for example a Git-ignored file where the target has a file), when the outgoing line was dropped (`REF_MISSING`), re-created (`REF_REPLACED`) or rebased (`BASE_CHANGED`, quarantines), and when the workspace is quarantined or crashed. A switch killed part-way leaves the workspace `quarantined_dirty` with a journal (`.vepo/workspaces/primary.transition.json`); it is not resumed. A file changed by an editor during the switch is not overwritten (`CHANGED_DURING_SWITCH`). Tested in `workspace_switch.rs`. Gaps: refusals exit `1`, not `7`; a symlink whose target text equals a regular file's bytes compares equal; dependency sync (`deps_synced`) is not implemented.

- **Creation & discovery:** On first use, creates the User Primary Workspace and prints its path on `stdout` (`SwitchResult` under `--json`). `vepo workspace path` prints it at any time. *(`implemented`)*
- **Workspace Git state:** The workspace owns a private Git index and private detached `HEAD`. Initially `private HEAD == base_oid`. If the user runs `git add` (staged-only content differing from disk) or `git commit` (private commits ahead of `base_oid`), `vepo switch` MUST preserve that state or refuse with `DIRTY_WORKSPACE` (exit `7`)—it MUST NEVER silently discard staged-only index changes or private commits (§9 #1). *(`partial`: refuses with `DIRTY_WORKSPACE` and names the `git reset` that gets out, but exits `1`; staged entries and private commits are never captured. `HEAD` follows the target's base since #29.)*
- **Ownership & lock:** Exclusive lock on User Primary Workspace; concurrent `vepo` operations exit `7` (`LOCK_BUSY`). NEVER retargets Private Session Workspaces. *(`partial`: a lock exists; contention exits `1`.)*
- **Outgoing capture & detached edits:** Captures working-tree edits into outgoing ref via 3-way semantic capture (§9 #1). Switching away from a `--detached` workspace with dirty edits requires `--save-as <ref>` or exits `7` (`DIRTY_WORKSPACE`). *(`implemented` since #29, except that refusals exit `1`. Capture keeps the line's earlier ops. A ref that advanced is composed 3-way only if it still descends from the workspace's Delta on the same base. `--save-as` is refused when the workspace is on a ref, or when the named ref exists.)*
- **Build caches vs. source files:** Untracked non-ignored source files are captured into the outgoing ref and removed on switch. Gitignored incremental build caches (`target/`, `.next/`, `.pytest_cache/`) are preserved across `vepo switch` in the User Primary Workspace. *(`implemented` since #29: untracked files, including those in new directories, are captured and removed; ignored files that the target does not have are left alone.)*
- **Lockfile / dependency change:** Synchronizes dependencies when `deps_fingerprint` changes (reporting `deps_synced: true` and phase timings in `--json`). *(`planned`)*
- **`mtime` contract:** Changed files (including rewinds) MUST receive a monotonically newer `mtime`. Unchanged files MUST preserve their existing `mtime`. *(not verified for `switch`; tested for Slots in `phase2_warm_mtime_preservation_and_vepo_gc`)*

#### `vepo status [--all]`  (`partial`)
Checkout-free cockpit returning `StatusResult`: active refs, `delta_id`s, `base_oid` drift, `workspaces[]`, `advisories`, and per-ref `verification_status`.

> **Status:** `vepo status [--json] [--target-ref <ref>] [--watch-target]` lists the host branch and HEAD, every Delta (ops, conflicts, `landed`), a conflict radar, active Slots and mounts. Since #30/#32 the base relation comes from Git ancestry (`base_relation`: same, behind, ahead, diverged, unrelated, unknown; shallow clones report unknown). Both CLI and MCP keep `base_relation` independent of content. For a strictly behind base, `landed` means every touched saved leaf matches HEAD, including kind and mode, with at least one edit and no conflicts or read errors. It says nothing about publication or unsaved work. Only a strictly behind base with `landed: false` reports `behind_head: true`, and `rebase_recommended` also requires at least one operation ([D5](#d5) fixed). The CLI reports unsaved Slot edits (`unsaved_changes`, `unsaved_state`, `unreachable_slots`; [D6](#d6) partly fixed). Missing: `--all`, `workspaces[]` (the User Primary Workspace is still not listed), `advisories`, `verification_status`, `schema_version`. Tested in `status_base_relation.rs`.

CLI and MCP also compare each saved base with one locally resolved target. Target detection reads local refs without requesting a network fetch. A local symbolic `refs/remotes/origin/HEAD` selects its branch even if that branch is unavailable. Otherwise the default is `refs/remotes/origin/main`, falling back to `refs/heads/main` only without origin. Override it with a full `refs/heads/…` or `refs/remotes/…` name via `--target-ref` or MCP `target_ref`. JSON includes `target_ref` and `target_oid` at the top level. An unavailable target has a null OID and an unknown relation. Each Delta reports `target_relation`, `target_commits_ahead` (commits only in its base), `target_commits_behind` (commits only in the target), and `target_advanced` (true only when the base is strictly behind). Divergence requires separate attention. The `landed` field indicates only that the base is strictly behind local HEAD and the saved changes match HEAD at every touched path, including file type and executable mode. It establishes neither publication to the target nor the safety of dropping a task. Check for unsaved work separately. A cached branch can lag the remote. CLI status compares active and unreachable Slots using each lease’s recorded base, which can differ from the saved Delta.

`vepo status --summary` and MCP `vepo_status` with `summary: true` read saved inventory from an initialized store. Both return `summary: true`, local HEAD and target identity, and one row per saved name with `delta_id`, `base_oid`, `ops` and `conflicts`. These counts describe saved edits and existing conflicts. The `skipped` list explicitly identifies omitted analysis. Use full status for ancestry, saved-content matches, pairwise conflict warnings and CLI Slot information. Unreadable rows fail the summary.

`vepo status --watch-target` prints an initial report and samples the local target every three seconds until interrupted. A change of resolved ref or commit, including loss or recovery of the ref, triggers another full report. With `--json` each report occupies one line of NDJSON. Intervening changes can be missed. Changes to Deltas, Slots or HEAD alone do not trigger output. The watcher never fetches branch updates, edits or rebases. On a partial clone, Git may retrieve missing objects when comparing saved content. Run `git fetch origin` separately to refresh remote-tracking refs.

#### `vepo drop <ref> [--force]`  (`partial`)
Deletes `<ref>` and its `refs/vepo/<ref>` mirror. `<ref>` is always required (never inherited). Immutable Deltas remain inspectable via `vepo log --all-dangling` until `vepo gc`. Refuses with exit `7` (`DIRTY_WORKSPACE`) if bound to a workspace with uncaptured edits, staged-only index changes, or uncaptured private commits unless `--force` is passed.

> **Status:** `vepo drop <ref>... [--force]` deletes one or more refs; the target is always required, and `vepo undo` restores a dropped ref. Since #31 an open Slot for the Delta is closed first; if it holds unsaved changes (or vepo cannot tell), `drop` refuses with exit `7` (`DIRTY_WORKSPACE`) naming the Slot and paths, and `--force` saves the work as `recovered/<delta>-<unix time>` before dropping ([D9](#d9) fixed; tested in `drop_refuses_with_unsaved_slot_work_and_force_saves_it`). MCP `vepo_drop` takes `force`. Since #29 it also refuses (exit `7`) to drop the ref the User Primary Workspace holds unsaved work for, unless `--force` is passed (the work stays on disk, and the next switch refuses until it is recovered into a new ref). MCP `vepo_drop` does not have this check yet. Not implemented: `vepo log --all-dangling` (MCP `vepo_log` accepts `all_dangling`). There is no Git mirror to delete.

#### `vepo workspace <path | list | stop [--all] | recover <id> [--as <ref>] | purge-quarantined <id>>`  (`partial`)
- `path`: Prints the User Primary Workspace path (exit `2` if not created yet). *(`implemented`, except that it exits `1`, not `2`, when the workspace has not been created.)*
- `list`: Lists all workspaces (`active`, `idle_clean`, `crashed_dirty`, `quarantined_dirty`) with PID, bound ref, readiness, last use, idle duration, pending writes, reuse eligibility, RSS, and disk accounting. *(`partial`: lists the User Primary Workspace only; Slots are listed by `vepo slot ls`. Since #29 its state is derived live: `idle_clean`, or `active` with `pending_writes` while it holds unsaved work; writes back only under the workspace lock with compare-and-swap.)*
- `stop [--all]`: Gracefully stops idle resident worker daemons (or all non-active daemons). *(`partial`: the User Primary Workspace runs no daemon and is skipped.)*
- `recover <id> [--as <ref>]`: Captures/exports working tree, staged index entries, and private commits from a `quarantined_dirty` or `crashed_dirty` workspace into `<ref>` and transitions it to `idle_clean`. *(`partial` since #29: captures the working tree into `<ref>` (default: the bound ref), binds the workspace to it, checks the directory equals its view, then marks it `idle_clean`. An existing ref other than the bound line is refused (`REF_EXISTS`). A quarantined, crashed or older-version workspace can only be recovered into a new ref, which means an interrupted switch, or an undo or rebase of the bound line, forces a new ref. Staged-only index entries and private commits make `recover` refuse instead of being captured.)*
- `purge-quarantined <id>`: Explicitly discards a `quarantined_dirty` workspace. *(`implemented`; since #29 it also accepts `crashed_dirty` and records left by older `vepo switch` versions, clears the interrupted-switch journal and prunes the Git worktree. Not exercised by a test.)*

---

### 3.4 Inspection, Direct Editing, Integration Review & History (Checkout-Free)

All commands in this section are normatively **checkout-free**. Every read/search response includes `observed_view` (`"bound_delta"` | `"latest_ref"` | `"workspace_disk"`).

> **Status:** checkout-free: `implemented` (these commands read Git objects and the store; none writes the host working tree). `observed_view`: `planned`. `-t <target>`: `planned` everywhere (target is the first positional argument).

| Command | Signature | Notes | Status |
|---|---|---|---|
| `read` | `vepo read [-t <read_target>] <path> [--lines <start:end>] [--symbol <name>] [--watch]` | Prints file or symbol content; `--json` includes `digest`, `observed_view`, `binary`, `mode`, `symlink_target?`. | `partial`: `vepo read <target> <path>` with `-n/--lines`, `--symbol`, `--outline`, `-N`. `--json` exists but returns `delta_id`, `path`, `content` and `executable`, not the fields listed here. Missing `-t`, `--watch`. |
| `read-batch` | `vepo read-batch --delta <id> [--delta <id> ...] <path>...` | Read the same paths across saved revisions in one JSON response. | `implemented` |
| `grep` | `vepo grep [-t <read_target>] <pattern> [--path <glob>...] [--fixed] [-i] [-w] [-C <n>] [--limit <n>] [--watch]` | Exit `0`/`1`/`2` (§3.2). Rust `regex` dialect; skips binary/invalid-UTF-8 by default; does not follow symlinks; respects `.gitignore`. `complete: true` guarantees exhaustive equivalence (§9 #2). | `partial`: `vepo grep <target> <pattern> [paths...]` with `-m/--max` (default 100), `--def`. Exit codes implemented. Missing `-t`, `--path`, `--fixed`, `-i`, `-w`, context lines, `--limit`, `--watch`, `complete`. Note: `-C` is already the global `--repo` flag, so the context flag needs another name. |
| `find-files` | `vepo find-files [-t <read_target>] [--glob <pattern>...] [--limit <n>]` | Lists paths in Delta view. | `planned` in the CLI (`vepo ls <target> [dir]` lists paths); MCP `vepo_find_files` exists with different parameters. |
| `find-symbol` | `vepo find-symbol [-t <read_target>] <name> [--path <glob>...]` | Locates symbol definitions across the Delta. | `planned` in the CLI (`vepo grep <target> <name> --def` does this); MCP `vepo_find_symbol` exists. |
| `symbols` | `vepo symbols [-t <read_target>] <path>` | Lists Tree-sitter declarations and semantic keys. | `partial`: positional target; no `-t`. A path that does not exist in the target is an error (``file `<path>` not found on `<target>` ``, exit `1`); a file without declarations prints nothing and exits `0`. |
| `context` | `vepo context [-t <read_target>] <path> <symbol> [--watch]` | Prints declaration body + digest. | `planned` in the CLI; MCP `vepo_context` exists. |
| `edit` | `vepo edit [-t <write_target>] <path> (--replace <old> --with <new> [--all] \| --create --content <text> \| --patch <file>) [--expected-digest <hex>] [--expected-delta <id>]` | `--replace` requires a unique match unless `--all` is passed (exit `2` on 0 or >1 matches). Preserves file mode; refuses binary files unless `--patch` is binary-safe. Exit `4` on CAS mismatch. | `partial`: `vepo edit <target> <path>` with `--replace/--with/--all`, `--file`, `--stdin`, `--batch`, `--submit`, `--json`, `-m`. Supports `--expected-digest` and `--expected-delta-id` (hidden alias `--expected-delta`), corresponding to MCP `expected_digest` and `expected_delta_id`. Missing `-t`, `--create`, `--content`, `--patch`. Matches are non-overlapping. Match errors and CAS mismatches (`STALE_READ`) exit `1`. |
| `batch-edit` | `vepo batch-edit [-t <write_target>] --stdin [--expected-delta <id>]` | Atomic multi-file JSON edit batch (`BatchEditInput` → `BatchEditResult`). | `planned` as a command; `vepo edit <target> --batch <file\|->` and MCP `vepo_batch_edit` exist. Both check a supplied Delta ID once and each item’s digest against the result of preceding items. A failed precondition rejects the whole batch. |
| `mv` / `rm` | `vepo mv [-t <write_target>] <src> <dst> [--expected-delta <id>]` / `vepo rm [-t <write_target>] <path> [--expected-delta <id>]` | Atomic rename/removal preserving executable mode and symlink targets. | `partial`: positional target, `-m`; missing `-t`, `--expected-delta`. |
| `diff` | `vepo diff [read_target] [--ops-only] [--integration] [--against <ref:\|id:\|git:>]` | `--integration` (for multi-parent Deltas) shows per-parent provenance: which parent edits were retained, altered, dropped, or ambiguously combined. Always includes `advisories`. | `partial`: target required; `--ops-only`, `--integration`, `--stat`, `--tool`, path filters. Missing `--against`, `advisories`. |
| `log` | `vepo log [read_target] [--limit <n>] [--all-dangling]` | Ancestry with immutable IDs. `--all-dangling` discovers dropped refs before `gc`. | `partial`: target required; `-l/--limit`. `--all-dangling` is `planned` (MCP `vepo_log` has `all_dangling`). `vepo op log` lists ref transitions. |
| `history-query` | `vepo history-query [read_target] (--grep <pattern> \| --symbol <path::name>) [--fixed]` | Replays a scoped query across retained Delta ancestry and sibling refs to report which edit introduced, modified, or removed a match/declaration (labeling missing GC'd history as `"unknown"`). | `partial`: target required; `--grep`, `--fixed`, `--json`; walks first-parent ancestry only (max 64). `--symbol` and sibling refs are `planned`. |
| `undo` / `redo` | `vepo undo [write_target]` / `vepo redo [write_target]` | Lossless ref-log navigation. | `partial`: `vepo undo [op_id] [--ref <name>] [--force]` undoes op-log entries (drop, rebase, compose, edit). `vepo redo <ref>` returns the ref to the revision the last `rewind` or `undo` moved it away from, one step per call, and prints `Nothing to redo` (exit `0`) when there is none. Saving new work on the ref, or dropping it, clears what could be redone, so a redo never discards newer work. A redo is recorded in the op log as `redo`. A Delta ID is `IMMUTABLE_TARGET` (exit `2`). |
| `rewind` | `vepo rewind [write_target] <delta_id>` | Repoints ref to an earlier immutable `delta_id`. | `partial`: `vepo rewind <ref> [N]` / `--steps N` moves back N first-parent steps; no `<delta_id>` form. Asking for more steps than the ref has earlier revisions fails (exit `1`, ``cannot rewind `<ref>` by N: ...; nothing changed``) instead of stopping at the root. A Delta ID is `IMMUTABLE_TARGET` (exit `2`) and creates no ref. The move is recorded in the op log as `rewind` and can be reversed with `vepo redo`. `vepo unrecord <ref> <path> <key>` follows the same target rule and fails, writing nothing, when the Delta has no such operation. |
| `assumptions` | `vepo assumptions <list [read_target] \| drop <assumption_id> \| ack <assumption_id> [--for <delta_id>]>` | Manages recorded assumptions; `ack` suppresses repeat warnings for `(assumption_id, candidate_delta_id)`. | `partial`: all three subcommands exist; nothing records assumptions, so the list is always empty in practice. `vepo assumptions list` says so in a note on `stderr` (not with `--json`): an empty list is not evidence that nothing was assumed. |
| `logs` | `vepo logs <log_id> [--offset <bytes>] [--limit <bytes>] [--stream <stdout\|stderr\|combined>]` | Retrieves full bounded logs emitted by `run`, `verify`, `compare`, or `queue`. | `implemented` (plus `--json`). `--stream` accepts only `stdout`, `stderr` and `combined` (default); any other value is a usage error, exit `2`. |

#### `vepo read-batch`

```sh
vepo read-batch --delta "$left" --delta "$right" src/main.rs src/lib.rs
```

Supply full lowercase 64-hex saved Delta IDs with pinned Git bases and canonical repository-relative paths to regular files. A missing revision or file, unresolved conflict, marker path, symlink or other invalid input fails the entire request. The limits are 4,096 revision–path pairs and 64 MiB of cumulative file bytes before deduplication.

Success always returns one JSON object. The `paths` and `revisions` arrays preserve input order and duplicates. Each revision contains its `delta_id` and a `files` array aligned with `paths`. Each file records `executable` and `digest`. Use the BLAKE3 hex digest to look up `blobs[digest]`. Encode a JSON string as UTF-8 or take the integer array as raw bytes. Identical bytes share one blob. Check results can still depend on the path, mode, dependencies and toolchain.

#### `vepo edit --json`

On success, `--json` returns the named `target`, the full `previous_delta_id` used as input, the full saved `delta_id`, and the total `ops_count` in that revision. The receipt identifies this write even if another writer has already advanced the name. For a batch, one receipt covers the entire atomic edit.

Use `--expected-delta-id` to require the revision you read. Pass the returned `delta_id` to readers or as the guard for your next edit. If the guard fails, re-read the current revision before retrying.

`submission` is null unless `--submit` succeeds, in which case it contains the team watcher's response. A submission failure after a save exits with an error identifying the saved ID. Check team status before resubmitting that ID.

---

### 3.5 Execution & Verification Commands

All execution commands include `execution` observability metadata (`worker_tier`, `previous_delta_id`, `changed_paths_count`, `reuse_reason`, `deps_synced`, `total_ms`, `phases_ms`). *(`partial`: `verify --json` includes `execution`; `run` prints a one-line timing summary and can write `--manifest`.)*

#### `vepo run [-t <target>] [--readonly <path>...] [--allow-readonly-warn] [--no-capture] [--timeout <sec>] -- <cmd...>`  (`partial`)
Executes `<cmd...>` in an exclusive Private Session Workspace.
- With capture (default), `<target>` is a `WriteTarget`. A native one-shot run compares the checkout before and after the child, including when the child exits nonzero. It compares bytes, executable bits, link targets and deletions. Git and Delta source take precedence over ignores. Untracked dependency and build roots, generated artifacts, configured sync files and Vepo metadata have separate rules.
- For a Git-backed native directory, Vepo reads the saved Delta back and checks the projection of each changed source path before conditionally advancing the named target. It checks the directory again before resetting it. Stop writers before the child exits. These checks do not fence background writers.
- A refused capture, including private staged changes, leaves the checkout for inspection. `CAPTURE_FAILED` reports the child status when known, the recovery path and whether a new Delta was confirmed. If cleanup failed after saving, use the reported Delta ID for saved changes. The directory may already be partly reset. Inspect the working files and Git index and copy any remaining edits before retrying. A held directory consumes pool capacity and is skipped by ordinary reuse and garbage collection.
- Native pool reuse checks the paths changed between Git bases and any retained overlays. If a path has an unexpected edit, an unsafe parent or an ambiguous spelling, the command can refuse before launch. The directory stays dirty for inspection. Retry to use another available directory. Older retained overlays without matching metadata also require a fresh directory. This check does not certify untouched paths, exclude late writers, or replace private verification.
- With `--no-capture`, `<target>` is a `ReadTarget`. The default local directory path checkpoints pending leased work, resolves the saved target and creates a private directory. Named builds retain artifact handoff and the ordinary build caches. Current Git and Delta paths, including deletions, take precedence over imported artifacts. An uninitialized submodule remains an empty directory with an index gitlink. Capture-off hooks run from the checkout. Explicit alternative CLI run backends and Linux options requiring OverlayFS retain backend-specific behavior.
- `--readonly <path>`: Enforced via OS sandbox; if unavailable in a nested sandbox, exits `125` (`SANDBOX_UNAVAILABLE`) unless `--allow-readonly-warn` is passed. *(`partial`: `--readonly` exists (Seatbelt on macOS, overlay on Linux); `--allow-readonly-warn` and exit `125` are `planned`.)*
- Background child processes spawned by `<cmd...>` that remain alive prevent the workspace from returning to `idle_clean` (workspace stays `active` until process group exits or is stopped). *(not verified)*

> Target is positional (`vepo run <target> -- <cmd>`); `-t` and `--timeout` are `planned`. The binary has many flags this spec does not describe (`--backend`, `--sudo`, `--net-isolate`, `--no-sandbox`, `--env-file`, `--on-mount`, `--on-teardown`, `--keep-artifacts`, `--writable-deps`, `--pty`, `--manifest`, ...).

For a Linux virtual diagnostic, use `vepo run <target> --virtual --no-capture -- <cmd...>`. Adding `--installation <id>` or specifying it alone with capture disabled selects a frozen pnpm image. See [selection and isolation](DEPENDENCY_ISOLATION.md#virtual-diagnostics-on-linux).

#### Live diagnostics

Run `vepo live [--jobs N]` in the foreground. Feed one complete snapshot per line on stdin. Read stdout concurrently for JSON events. The caller must approve both the immutable source and the exact command. Vepo does no shell expansion. For example, substitute full saved Delta IDs for A1, A2 and B1 before sending these lines.

~~~jsonl
{"generation":1,"checks":[{"key":"unit","inputs":["A1"],"argv":["/usr/bin/python3","-IB","-m","unittest"]},{"key":"client","inputs":["A1","B1"],"argv":["/usr/bin/python3","-IB","-m","unittest","integration"]}]}
{"generation":2,"checks":[{"key":"client","inputs":["A2","B1"],"argv":["/usr/bin/python3","-IB","-m","unittest","integration"]}]}
~~~

- Use 1–4 jobs (default 2). Each line allows 65,536 bytes excluding LF, a strictly increasing positive unsigned 64-bit `generation` and 1–32 checks. Unknown fields and duplicate keys are invalid.
- A check requires a unique `key` of 1–64 ASCII letters, digits, dots, underscores or hyphens, 1–16 distinct ordered `inputs` and an `argv` array of 1–128 strings with a nonblank program and no NUL. Optional fields are `installation` and `readonly_paths` (up to 128 canonical repository-relative paths). Omit `installation` for source only. All IDs must be 64 lowercase hexadecimal digits. Names, prefixes and drafts are invalid here.
- Start with a single saved Delta. For multiple inputs use independent additions or replacements of ordinary files on one Git base, with disjoint paths and no shared edits, moves, deletions, directory collisions or symlink aliases. Conflicts or inability to verify the composed paths, bytes and modes cause refusal before dispatch.
- Each generation replaces the whole list. Here generation 2 drops `unit` and changes `client`. Superseded queued work never starts. An obsolete running command can finish privately with `stale: true`. Only unchanged outstanding checks can follow a new generation. Changing any field, even input order, breaks continuity. Reverting a change starts fresh. Omit completed checks to avoid rerunning them.

Read the `event` field for `accepted`, `started`, `superseded`, `finished`, `failed`, `cancelled` or `summary`. Match check events by generation, key and exact inputs. For a terminal event, `started_generation` identifies the launch and `generation` identifies the snapshot receiving the result. Stale events keep their original generation and count toward no snapshot. Compare `integrated` with `diagnostic.delta_id` and check `diagnostic.receipt.retired` before using a result. Read child output under `diagnostic.exec`. Infrastructure failures can supply `error` without a diagnostic. EOF closes admission and drains work. Require a clean exit and a successful summary for the latest nonempty generation. Protocol errors terminate the session. On interruption or output failure, discard partial results and resubmit. No durable session, verification credit or publication follows.

For MCP call `vepo_live` with one snapshot and an optional job count. For example, replace A1 with a full ID in these tool arguments.

~~~json
{"snapshot":{"generation":1,"checks":[{"key":"unit","inputs":["A1"],"argv":["/usr/bin/python3","-IB","-m","unittest"]}]},"jobs":2}
~~~

The serialized snapshot limit is 65,536 bytes. The response text carries JSON with `passed` and `events`. The serialized events share a 16 MiB limit. Check for tool errors before reading results. Calls are finite and independent.

##### Share one build across checks (experimental Linux CLI)

Run `vepo live --artifact-dir build/out --jobs 2` with **one** snapshot and close stdin. Replace A1 and B1 with full saved IDs. This example assumes `build/` exists, `build/out` is absent and `input.txt` is identical in both views.

~~~jsonl
{"generation":1,"checks":[{"key":"build","inputs":["A1"],"argv":["sh","-ec","mkdir build/out && cp input.txt build/out/data"]},{"key":"compare","inputs":["A1","B1"],"argv":["cmp","input.txt","build/out/data"]},{"key":"size","inputs":["A1"],"argv":["test","-s","build/out/data"]}]}
~~~

- The first check produces the directory. The other 1–31 checks can run concurrently after the producer succeeds and its virtual filesystem retires. Producer failure blocks every consumer. Each consumer sees the same read-only bytes in its own Linux FUSE view. Other writes stay private.
- Each consumer must start its `inputs` with the producer's exact ordered IDs and match its `installation` and `readonly_paths`. **You must include every build dependency in the producer view.** Vepo cannot tell whether an extra input changes a build through file discovery or configuration. When in doubt, build independently. Trust the producer and its outputs as you would the command itself.
- Use a canonical relative path with existing directory parents. Source and deletion collisions are refused. Include at least one regular file. Directories count toward the 16,384-entry limit, including the root. File buffers may retain at most 128 MiB in total. Symlinks, deletion markers, special mode bits and reserved paths are refused. The transfer preserves executability and normalizes permissions without preserving timestamps.
- Match `diagnostic.receipt.artifact` across checks by `producer` (the producer's integrated Delta ID), `path` and `digest`. Only this process shares the directory. A new invocation rebuilds it and reruns every check. MCP `vepo_live` does not offer this option.

#### `vepo verify [read_target...] [--mode <standard|counterfactual>] [--policy <name>] [--test-paths <glob>...] [--test-ops <op_id>...] [--test-ids <id>...] [--ablate <op_id|decl_key>...] [--ablate-all] [--allow-opaque-exit-code] [--reruns <n>] [--timeout <sec>] -- [cmd...]`  (`partial`)
Runs a diagnostic against a projection of the selected candidate. Each distinct input spelling is resolved once per composition. Ordered inputs drive both projection and reporting. This does not provide an atomic multi-ref snapshot. Both JSON modes report `publication_eligible: false`. Stored records remain readable. **Never mutates author refs.** *(`--reruns` and `--timeout` are `planned`; the rest of the flags exist.)*
- **Execution requests.** CLI and MCP select the backend and check command from one configuration snapshot. A live lease can serve a compatible local capture. An incompatible active lease blocks a second capture. MCP run and check refuse configured checkout hooks or unsupported external backends before launching the command. Use the CLI for those operations. The plugin, VM and remote transports refuse projected symlinks they cannot represent.
- **Private checks.** Every standard or counterfactual variant, compare cell and executed queue candidate gets a fresh root. CLI and MCP checks first save pending lease edits. Only the native directory path (`auto` or `mac-skeleton`) supports these diagnostics. Unsupported backend selections and unresolved submodules refuse with `PRIVATE_EXECUTION_UNAVAILABLE`. Compare requires resolved inputs on one base. Queue without a command performs composition only.
- **Source observation.** Vepo enumerates the pinned commit, projects typed Delta leaves, prepares dependencies and declared configuration, then compares the native source directory before launch. A mismatch fails with `SOURCE_MISMATCH`. Diagnostics avoid implicit build artifacts and default host config discovery. Dependency and build directories are excluded from the general extra-file walk, but explicitly projected entries there are checked individually. An interrupted job can leave temporary files. Vepo never selects that directory for another job.
- **Mutation limits.** For newly executed private checks, `runner_mutated_inputs` reports a net difference in projected inputs at command exit. Added outputs outside the input set, edits restored before inspection and writes after inspection can escape detection. A false value cannot authorize landing. Stored legacy verdicts may never have observed inputs.
- Either `--policy <name>` or `-- <cmd...>` is REQUIRED (exit `2` `POLICY_REQUIRED` if neither). *(`partial`: refused with a `POLICY_REQUIRED` message, exit `1`.)*
- **`--mode standard`:** Privately composes targets (exit `3` on conflict), executes command, records `Verdict` (`passed` | `failed` | `inconclusive`), returns `advisories`. *(`partial`: conflicts exit `2`; a failing command's own exit code is passed through instead of `6`.)*
- **`--mode counterfactual`:** *(`partial`: implemented in `verify_engine.rs` with the exit-code mapping of §6.3; not checked end to end in this review.)*
  - **Regression test identification:** Identifies the regression test set `T_reg` via `--test-ids` / `--test-paths` / `--test-ops`, or automatically from test declarations added/modified in `test_ops` (reported in `CounterfactualMatrix.split`). If no regression tests can be identified or split cleanly, returns `inconclusive` (`split_ambiguous` / `no_test_ops`).
  - **Checks (pinned identical test contents, runner config, and comparable `deps_fingerprint`/`env_fingerprint` across all checks):**
    1. `base_plus_test`: `base_oid + test_ops` MUST compile/load cleanly (`setup_or_compile_error: false`), execute `T_reg`, and fail by assertion on a non-empty subset `F_reg ⊆ T_reg`. *(Unrelated pre-existing test failures outside `T_reg` MUST NOT satisfy bug reproduction.)*
    2. `fix_plus_test`: `candidate` MUST execute every `t ∈ F_reg` and pass all of them without introducing new failures absent on `base_oid`.
    3. `ablation` *(only when `--ablate` is provided, or `--ablate-all` with ≥2 distinct `impl_ops`)*: removing the op MUST cause ≥1 `t ∈ F_reg` to fail by assertion.
  - **Opaque exit-code rule:** Without a structured parser (`structured_test_ids`), `vepo` CANNOT prove that the exact same `t ∈ F_reg` failed on base and passed on fix; it MUST return `inconclusive` (`opaque_exit_code`). Passing `--allow-opaque-exit-code` records `evidence_level: "exit_code_only"` with `uncertainty_reasons: ["opaque_exit_code_cannot_prove_same_test_id"]` and NEVER satisfies a policy requiring `min_evidence = "structured_test_ids"`.
  - **New-API limit:** If a Delta adds a brand-new symbol imported by its test, `base_plus_test` fails compilation/import (`setup_or_compile_error: true`) → `inconclusive`. Use `--mode standard` for new-API features.

#### `vepo compare <read_target1> <read_target2> [read_targetN...] [--cross-test] [--test-from <read_target>] [--policy <name>] [--timeout <sec>] -- [cmd...]`  (`partial`)
Evaluates competing candidates on private workers and returns `CompareResult`. *(`--timeout` is `planned`.)*
- Default: runs the command against each candidate independently.
- `--test-from` requires `--cross-test` and a source with recognized test edits. An invalid selection fails before running any checks. Confirm the supplied test source appears in the returned matrix.
- `--cross-test`: extracts each candidate's `test_ops` (plus `--test-from <read_target>` if a third Delta supplies the regression test) and runs every test set against `base`, every individual candidate, and their composition.
- **Aggregate exit code:** `0` if at least one candidate passes all evaluated test sets cleanly; `6` (`VERIFY_FAILED`) if all candidates fail; `5` (`INCONCLUSIVE`) if all checks are inconclusive. *(`planned`: `compare` exits `0` whatever the outcome.)*

---

### 3.6 Composition, Conflict Lifecycle, Queue & Publication

#### `vepo compose <read_target1> <read_target2> [read_targetN...] [--as <ref>] [--preview] [--json]`  (`partial`)
Semantically composes 2+ Deltas into an immutable candidate `delta_id` (even when conflicted — **conflict-as-data**). *(`implemented`)*
- `--json` returns the candidate’s full `delta_id`, the ordered `pinned_delta_ids` resolved for this composition, `base_oid`, `clean`, and `conflicts`. Check input IDs before using the candidate because exact ref names take precedence over IDs.
- `--preview` (or omitting `--as`): creates the immutable candidate `delta_id` without creating or moving any ref. *(`partial`: omitting `--as` does this; the `--preview` flag is `planned`.)*
- `--as <ref>`: creates/updates `<ref>` pointing to the candidate `delta_id` **even if conflicts exist**, enabling `vepo resolve` on `<ref>`. *(`implemented`)*
- Replays recorded `Assumption`s from all inputs against the candidate and returns `conflicts[]` + `advisories`. Exits `3` (`CONFLICT`) if `conflicts.len() > 0`. *(`partial`: prints conflicts; no assumption replay (none are recorded); exits `0` with conflicts, or `2` with `--fail-on-conflict`. Also has `--drop-lockfile-conflicts`.)*

CLI and MCP conflict resolution require an existing named Delta. Choosing a side retains every operation from that side’s Delta in this conflict. A moved or deleted target causes publication to fail. A bare ID or prefix cannot create a new ref through resolution.

#### `vepo conflicts [read_target]` & `vepo resolve [write_target] <path> (--ours | --theirs | --file <path> | --stdin) [--symbol <key>]`  (`partial`)
> **Status:** `vepo conflicts <target> [--json]` is implemented (target required). `vepo resolve` exists with a different grammar: `vepo resolve <target> <conflict_id> (--side <N> | --drop)`. `--ours`, `--theirs`, `--file`, `--stdin` and `--symbol` are `planned`.

- **Multi-parent conflicts:** Each `Conflict` lists `contributors: [{ delta_id, ref?, snippet }]` for all participating inputs (2 or more). *(`partial`: `vepo conflicts --json` and MCP `vepo_conflicts` emit `id`, `path`, `key`, `reason` and `sides: [{ delta_id, op }]`, one side per input; there is no `contributors`, `ref` or `snippet`.)*
- **Resolution granularity:** `--ours` / `--theirs` resolves all conflicts in `<path>` unless `--symbol <key>` narrows it to a single declaration/hunk. *(`planned`; today one conflict id at a time)*
- **Durability & restrictions:** Every `vepo resolve` advances `[write_target]` atomically, so partial resolution survives interruption. While `remaining_conflicts > 0`, `vepo land`, `vepo export`, and `vepo verify` MUST refuse with exit `2` (`UNRESOLVED_CONFLICTS`). *(`partial`: `land`, `export` and MCP `vepo_export` refuse with an `UNRESOLVED_CONFLICTS: cannot <land | export> delta ...` message, exit `1` in the CLI; `verify` refuses on composition conflicts with exit `2`.)*

#### `vepo restack [write_target | --all] [--onto <git-rev>]`  (`planned`)
Re-anchors open refs onto `<git-rev>` (default: host `HEAD`) without touching disk. Returns `{ schema_version, onto_oid, results[] }` with per-ref `status`, `conflicts[]`, and `advisories`.

> **Status** — Use `vepo rebase` for a single Delta. The CLI has no `restack` command.

#### `vepo rebase <target> [--onto <rev>] [--expected-delta-id <full-id>] [--force] [--json]`  (`implemented`)

Re-anchor one Delta at a Git commit. The default destination for an ordinary rebase is `HEAD`. An annotated tag resolves to the commit it points to.

To rebase only the revision you reviewed, pass the exact ref name as `<target>` and its full 64-character lowercase hexadecimal Delta ID as `--expected-delta-id`. The guard applies even when the base already matches and even with `--force`. A malformed or stale ID gives `STALE_READ` (exit `1`) and leaves the ref untouched. With this guard, a target that resolves only to an immutable Delta gives `IMMUTABLE_TARGET` (exit `2`). A concurrent change to the ref prevents the rebase from overwriting that change.

On success, `--json` prints one object with `target`, `previous_delta_id`, `delta_id`, `base_oid`, `changed` and `conflicts`. Both Delta IDs are full IDs. `base_oid` is the resulting Git commit ID. When an ordinary rebase already has the requested base, `changed` is `false` and the IDs are equal. The receipt still counts any existing conflicts. A rebase that moves the ref sets `changed` to `true`. **Check the integer `conflicts` before proceeding.** An ordinary rebase can exit `0` with unresolved conflicts. Use `vepo conflicts <target>` to inspect them.

- **Ancestry.** A base ahead of, diverged from, unrelated to, or of unknown relation to the destination (including shallow-history gaps) causes exit `1` without moving the ref unless you pass `--force`. Forcing the rebase drops commits unique to the old base and can turn edits into conflicts.
- **User Primary Workspace.** Unsaved work on the line blocks a base change even with `--force` (exit `7`, `DIRTY_WORKSPACE`, ref untouched). Switch away to save the work or run `vepo workspace recover user-primary --as <new-ref>` first. A clean workspace allows the rebase. Edits made afterwards in that old-base projection cause quarantine at the next switch (`BASE_CHANGED`, tested in `rebased_line_is_never_put_back_on_its_old_base`).
- **Open Slots.** After a base change, sync refuses and explains how to remove and re-create the Slot. Reopening preserves local files in a recovery folder. In-place roll forward is planned.

For anchored text edits, Vepo expands the surrounding context until the target has one possible position or falls back to storing the file. Rebasing onto changed text reports a conflict if the original anchor is missing or has multiple possible starts, including overlapping matches. Reading a saved Delta on its original bytes retains the historical matching behavior. A change to the executable bit alone leaves those bytes unchanged.

Rebase and queue auto-rebase compare each touched Git entry by kind, exact bytes and executable mode. An unchanged base entry keeps the saved operations, including symlink replacements. Identical outcomes need no operation. Only competing regular files use hunk or symbol replay. Divergent link changes produce conflicts. Ordinary rebase records conflicts on the line and blocks export. Queue skips conflicted lines without moving their refs. A changed rename endpoint, an empty or NUL-containing link target, or a new path beneath an upstream symlink refuses rebase before updating that line. A pure rename preserves the raw Git link target even when it is non-UTF-8.

##### Rebasing after an ancestor lands with `--landed`

`vepo rebase <name> --expected-delta-id <full-child-id> --landed <full-ancestor-id> --onto <commit> [--json]`

Use `--landed` when the destination commit contains exactly the work of a saved ancestor and you want to keep the child's complete file tree. Supply both full Delta IDs. The child must be the current revision of the named ref. Both revisions must be conflict-free and share the same Git base. The destination commit must be a strict descendant of that base. Vepo checks the original commit parents, ignoring Git replacement refs. It refuses the operation if it cannot prove ancestry within 16,384 parent edges. Specifying the current base fails. The entire destination tree must equal the ancestor's projected Git tree. Even an unrelated file change in the destination fails this check. `--force` is incompatible with `--landed`.

Vepo derives new operations from the differences between the destination and the child. For example, if the ancestor changed a setting from `false` to `true` and the child restored `false`, the rebased child keeps the explicit revert. Before moving the ref, Vepo checks that the new revision projects to exactly the original child's tree. A failed check, an unsupported operation such as a rename in the landed ancestor, or a concurrent change to the guarded ref prevents the update.

Only `--landed` adds `landed_delta_id` to the JSON receipt. It identifies the full ancestor Delta ID. A successful result sets `changed` to `true` and `conflicts` to `0`.

#### `vepo queue [--jobs N] [--strict] [--auto-rebase] [--regen-lockfiles] [--isolate-budget N] [--json] <deltas...> [--verify <cmd> | -- <cmd...>]`  (`partial`)
Evaluates combinations of Deltas using pinned IDs. Without a command the queue checks composition only. The report has `publication_eligible: false` and `landed_oid: null`.

In `--json` reports, `input_delta_ids` maps each input name to the full Delta ID resolved at the start of the queue, including candidates rejected before or during auto-rebase. The aligned arrays `accepted` and `accepted_delta_ids` give the accepted names and effective revisions. A successful auto-rebase can make an accepted ID differ from its original input ID.

After a failed batch, `--jobs N` limits how many solo verification commands can run at once. Use `--jobs 1` to serialize expensive checks. N must be positive. By default the queue uses the detected parallelism (four if detection fails). The worker count never exceeds this default or the number of eligible candidates. This option does not limit threads inside a verification command or change the isolation budget.

> **Status:** The removed flags `--land`, `--delete` and `-m/--message` are usage errors (exit `2`). `--auto-rebase` rebases only bases strictly behind HEAD (#32). Other relations and lines with unsaved User Primary Workspace edits (#29) are reported as solo failures. `--policy`, `--expected-head`, `--expected-branch` and `--allow-dependent` are planned. The current implementation exits `1` when nothing is accepted and `3` for a partial result under `--strict`. Exit `8` is reserved.

<a id="queue-failure-isolation"></a>

**Queue failure isolation.** Add `--isolate-budget N` (1–256) with a verification command and 2–16 distinct, resolved Delta revisions at HEAD. This option conflicts with `--auto-rebase` and `--regen-lockfiles`. Use a trusted, repeatable command in a stable external environment. Exit 0 means pass, 1 means assertion failure, and other codes are inconclusive for isolation. Structural conflicts, incomplete logs, detected setup errors, changed source inputs and conflicting evidence cannot certify failures. The diagnostic has no publication authority and does not alter the queue's acceptance or exit policy.

If the full combination fails, the queue reuses observations from this invocation and checks the unmodified base before searching additional subsets in increasing size. The budget counts extra subset attempts, including the base and attempts that cannot execute. It excludes ordinary queue work. No extra subsets run after full success. The JSON report includes `isolation` only when the search runs.

| Field | Meaning |
| --- | --- |
| `sources` | Ordered names and full pinned Delta IDs. Bit 0 denotes the first source. |
| `observations` | Subset masks and reconciled checks. Mask 0 denotes the base. Logs and digests are included when available. |
| `minimal_failures`, `minimal_masks` | Failing groups by name and corresponding masks. Every proper subset must have passed. |
| `budget`, `checks_reused`, `additional_checks` | Requested limit, queue observations used and extra subsets attempted. |
| `base`, `complete` | Base result (true, false or null) and whether the minimal failure list is exhaustive. |
| `unresolved_count`, `pruned_count` | Unsettled subsets and subsets excluded because they contain an observed failure. A superset can still pass. |

An empty list with `complete: false` leaves the cause unresolved. Each result describes the supplied command on the pinned sources. Avoid inferring blame for an unrelated failure with the same exit code.

- **Proposed acceptance algorithm:**
  1. Test the full composed batch first. If it passes, accept all (exit `0`).
  2. If the full batch fails, test each candidate solo (in parallel). Candidates that fail solo are rejected (`solo_failed`) *unless* `--allow-dependent` is set (which keeps solo-failing candidates eligible during greedy accumulation).
  3. Starting from the empty set, greedily add remaining candidates in **left-to-right input order**, verifying each incremental composition; any candidate whose addition causes conflict or test failure is rejected (`conflict` or `incompatible_with:<candidate_delta_id>`).
  4. The **exact final accepted candidate** MUST have a passing `Verdict` before publication.
- **Outcome table** *(design; see status note above for today's exit codes)*:

| Outcome | Exit Code | `--land` Publication |
|---|---:|---|
| Entire batch passes | `0` (`OK`) | Allowed |
| Verified subset, best effort | `8` (`PARTIAL`) | Allowed (lands verified subset) |
| Verified subset, `--strict` | `8` (`PARTIAL`) | **Refused** |
| Nothing passes | `6` (`VERIFY_FAILED`) | **Refused** |
| Verification inconclusive | `5` (`INCONCLUSIVE`) | **Refused** |
| Unresolved composition conflict (all candidates) | `3` (`CONFLICT`) | **Refused** |
| Publication target (`HEAD` or branch) moved | `4` (`STALE`) | **Refused** |

#### `vepo land [write_target] [--message <msg>] [--require-verified] [--policy <name> | --verify-cmd <cmd> | --verdict <verdict_id>] [--expected-head <git-oid>] [--expected-branch <branch>] [--expected-delta-id <id> | --verified-input NAME=FULL_ID ...] [--no-verify]`  (`partial`)
Publishes `[write_target]` as a commit on the **host repository's current branch (`HEAD`)**. Queue publication is disabled.

`--expected-delta-id` requires the target to resolve to the supplied full ID at selection time. A mismatch exits 4 before publication or deletion. Use it even with an ID as the target to detect a shadowing ref. This selects an immutable revision and does not attest to any tests.

For a **group of named inputs**, repeat `--verified-input NAME=FULL_ID` in composition order. Supply at least two distinct names. The positional target must be the first name. Pin the expected branch and full HEAD commit and require a fresh read-only check. For example, with shell variables set to the exact reviewed IDs and host commit, run

```sh
vepo land api --verified-input "api=$api_id" --verified-input "client=$client_id" \
  --expected-head "$head" --expected-branch main --require-verified \
  --verify-cmd 'test -f api.ts && test -f client.ts' --json
```

The queue JSON arrays `accepted` and `accepted_delta_ids` supply aligned names and selected revisions. The queue snapshots `pinned_head` and `pinned_branch` before testing. The latter is the full symbolic ref or null for detached or unavailable branch information. The benchmark harness requires a local branch and forwards both pins to land, so switching branches at the same commit prevents publication. Review the selection, including any partial acceptance or automatic rebase. The queue grants no authorization. The landing command resolves the whole group together, requires each named revision to match its pin on the expected base, and composes without moving any source ref. It refuses unresolved conflicts. The final check runs on the prospective commit. Its `verification.ordered_delta_ids` are the selected source IDs and `verification.candidate_delta_id` identifies the composition. The publication guard checks all source refs together and excludes concurrent ref changes during Git publication. Any stale source ref blocks publication with exit 4. Group mode keeps all input refs and excludes `--delete` and `--expected-delta-id`.

After publication, `--delete` deletes the ref only if it still points to the landed Delta ID. A changed or absent ref leaves history untouched and returns `ref_deleted: false` with a warning. A database error during cleanup exits unsuccessfully and reports the published Git commit ID. Inspect the ref before retrying cleanup. Do not repeat the land command. Future queue publication must enforce the same conditional deletion.

> **Status:** target required; all flags except `--no-verify` exist (plus `--delete`, `--include-new`/`--yes`, `--json`). Since #31 `land` prints an `A`/`M`/`D` preview before writing; new files that were only captured from a Slot's disk need consent (a y/N prompt on a terminal, otherwise `NEW_FILES_UNCONFIRMED`, exit `1`, unless `--include-new`) ([D8](#d8) fixed); and commit messages made with Git in a Slot become the landed message ([D10](#d10) message part fixed). Tested in `local_file_safety.rs`. The base-mismatch message now advises by Git ancestry (#30).

- **Triple-pinned CAS.** Every landing pins repository identity, symbolic branch and HEAD commit. Switching branches even at the same OID or moving HEAD before publication exits `4`. Ordinary land selects the immutable Delta once. A later edit to its name does not replace that selection. Use verified landing to additionally require the name to remain current.
- **Host checkout safety.** All modes refuse local changes at touched paths and collisions with untracked or ignored files. Preflight reports `DIRTY_WORKSPACE` and exits `7`. Ordinary land allows unrelated staged and unstaged edits. Any explicit expected pin or verified landing requires a clean tracked checkout.
- **Recovery.** Vepo updates the Git ref under a prepared HEAD transaction with the index locked. It then confirms HEAD again and synchronizes the index and checkout. `SYNC_INCOMPLETE` reports the published commit when synchronization fails. If the publication acknowledgment was lost, the commit may already exist on the branch. Inspect the branch, index and working files before retrying. Preserve local work.
- **Ordinary fast-forward behavior.** Vepo records the previous commit in `ORIG_HEAD` and a fast-forward reflog message. After releasing the locks it asks `git hook run` to notify `post-merge` with argument `0`. Hook output goes to stderr. A failed hook produces a warning after publication. Vepo no longer invokes the Git merge porcelain, so merge-specific settings such as autostash do not apply.
- **Moved `HEAD` (`ref.base_oid != HEAD`):** Auto-composes `[write_target]` onto current `HEAD` (exit `3` on conflict). Under `--require-verified`, if auto-composition yields a different `commit_tree_oid`, landing is rejected (`VERIFY_FAILED`) until re-verified. *(`planned`: `land` refuses with exit `1` and advice that fits the base relation: rebase only when the base is behind HEAD.)*
- **Fresh verification.** Combine `--require-verified --verify-cmd <script>` for a named Delta on the pinned host branch. The CLI constructs one prospective commit, compares its typed raw tree to the Delta, and runs `/bin/sh -ec` under a mandatory read-only policy in an independent directory. The worker checks every installed entry inside the execution environment before the shell runs. Seatbelt on macOS and `/usr/bin/bwrap` with user and mount namespace support on Linux must be available. A nested sandbox can prevent qualification. No writable fallback is allowed.
- **Supported inputs.** Native private projection only. No host Git metadata, untracked files, artifact overlays, setup commands, services, synced files or environment templates. External links, gitlinks and tracked attributes files are refused. System tools remain part of the trusted runtime. Checks should use relative paths. This is a source-fidelity contract for cooperating developers and processes, without a claim of hermetic builds or protection against hostile host processes.
- **Evidence.** A passing attempt binds the actual commit and Git tree, ordered input, branch, manifest, checker, command digest, environment, protection and log hashes. The CLI rechecks these before publication, guards the named ref through branch CAS, checks the resulting branch and tree and reports the attempt under `verification` in JSON. Audit data lives in `.vepo/logs/<log_id>.attempt.json`. It is single-use. A failed or incomplete attempt blocks publication. Check the reported commit before any retry following a post-publication error.
- **Other selectors.** A lone selector, stored verdict, named policy or queue landing remains unavailable (exit 6). Do not retry without a required gate.

#### `vepo export [read_target] --branch <git-branch> [--force]`  (`partial`)
Exports `[read_target]` to a standard Git branch without touching host `HEAD`. `--force` MUST refuse (exit `7` `LOCK_BUSY`) if `<git-branch>` is currently checked out in the host repository or any linked Git worktree.

> **Status:** implemented with target required and `-b/--branch`, `--force`, plus `--push`, `--pr`, `--append`, `--merge-parent` and PR options. Refusing a checked-out branch is implemented but exits `1`, not `7`. With `--push` or `--pr`, a named target defaults to `vepo/<name>`. For an ID or prefix, the CLI can derive that default only when exactly one name points to the revision. Pass `--branch` to select the destination explicitly.

---

### 3.7 Setup, Observability & GC

| Command | Description | Status |
|---|---|---|
| `vepo setup <claude\|codex\|cursor\|windsurf\|zed\|vscode\|opencode\|rg\|merge-driver> [--global]` | Installs hooks, shims, and/or MCP config. | `implemented` (also `codex-app`, `t3code`, `gemini`, `all`, `--shim-dir`, `--no-shim`, `--uninstall`). `setup codex-app --uninstall` and `setup codex --global --uninstall` remove what vepo added to `~/.codex/config.toml` and leave the rest of the file byte for byte as it was. Re-running `vepo setup codex` rewrites a `PostToolUse` hook entry that is exactly the one an earlier build wrote (matcher `apply_patch\|shell`, the single `vepo slot sync --from-hook` hook) to the current matcher; an entry that differs in any way is left alone ([CODEX.md](CODEX.md)). |
| `vepo doctor` | Checks repo opt-in, hooks, shims, workspace states (`crashed_dirty`, `quarantined_dirty`), incomplete `land` syncs, lock health, and Git limits. | `partial`: checks binary, PATH shims, opt-in, Slots, HEAD indexes and backends (`--json`). Does not report the User Primary Workspace or incomplete `land` syncs. |
| `vepo stats [--repo <path>] [--repo-only] [--since <dur>]` | Reports local usage, operation latency, run overhead, lifting coverage, failures and saves. The default report includes all stores in the local events directory, even with `--repo <path>`. | `implemented` (also `--all`, `--json`, `--compare`, `--build`) |
| `vepo gc [--dry-run]` | Reclaims unreferenced Deltas and `idle_clean` workspaces only. `--dry-run` reports reclaimable bytes, retained bytes, and retention reason per resource class with explicit logical/physical/shared/unknown disk accounting. See §9 #6 for mandatory GC roots. | `partial`: `vepo gc` sweeps stale skeleton caches and orphaned per-Delta artifact directories; `--all` also sweeps machine-wide caches and pools for **every** repository; `--prune-landed` drops refs whose saved changes match local HEAD under the same comparison as CLI status. Check for unsaved work before pruning. Since #31 it never deletes a pooled Slot marked dirty or quarantined (and `--all` skips pools containing one), and it removes this repository's recovery folders only when older than 30 days, or older than 7 days beyond the newest 20 (`gc_keeps_a_slot_marked_dirty`). Per-class logical/physical/shared accounting is `planned`. |

`vepo stats --repo-only` includes only events whose repository ID matches the selected store’s existing `.vepo/store-id`. A Slot selects its owner repository. Untagged events are excluded before aggregation, including for `--build` and `--compare`. Missing, unreadable or invalid IDs cause an error without creating a store ID. Scoped JSON reports include `"repo_only": true` and omit the ID itself.

Use `vepo stats --repo-only --json` to inspect `slot_operations`. It breaks down the same samples counted in `operations["cmd:slot"]` by subcommand. Older events and unknown operations appear under `unclassified`. The `sync_hook` bucket counts `slot sync --from-hook` calls without an explicit target, including calls that found no active Slot. These timings alone cannot tell you whether a checkpoint saved changes. The operation label records neither targets nor hook input. The `--compare` view keeps the combined Slot total.

For `mcp --integrate`, the JSON `integration` object counts completed worker evaluations by outcome, including superseded work. Repeated reads of the same result and entries discarded before evaluation do not count. A failing diagnostic does not count as a failed MCP call. Queue time starts when the session enqueues a candidate. Evaluation time includes any subset search. Total latency sums both for each candidate before calculating percentiles. It excludes discovery before enqueue and delivery to the client. Compare builds with `integration:queue`, `integration:evaluation` and `integration:total`.

The `additional_checks` and `checks_reused` totals come from available isolation reports. An attempt can stop during preparation, and abandoned searches can lack a report. Reuse counts observations supplied to the search, including the original failed check. These counts cannot establish CPU or wall time saved. Integration events omit commands, author names, revisions and output. Set `VEPO_EVENTS=off` on the MCP process to disable recording.

The `run_context` section groups the same overhead samples as `run_overhead` by how Vepo obtained the checkout. Each run contributes to one group. A leased run always appears under `leased`. Fresh private runs appear under `private_diagnostic` for checks or `private_build` for capture-off builds. Other projectors report `projected_cold`, `projected_warm` or `projected_unknown`. Older events and unfamiliar contexts appear under `unclassified` unless the lease flag identifies them. Empty groups are omitted. Comparison rows use the prefix `run_context:`.

A cold private checkout can still reuse cached source files or build inputs. Neither breakdown measures cache hits or time saved. Overhead is elapsed run time minus child execution time.

---

## 4. Zero-Instruction Agent Interface (Transparent Layer)

An off-the-shelf coding agent using only ordinary filesystem operations, `rg`, `git`, and test commands receives isolation, durability, and advisories without custom prompts or MCP.

> **Status: `partial`.** Isolation and capture through Slots work for the tested Claude Code and Codex paths (`agent_contract.rs`). Hook advisories and assumption replay are `planned`.

### 4.1 End-to-End Agent Behavior Guarantees

| Ordinary Agent Behavior | Normative Guarantee | Status |
|---|---|---|
| Starts from a nested directory | Walks ancestors to discover `.vepo-slot-meta` and owning repo root. | `implemented`: works in Slots and, since #29, in the User Primary Workspace. A linked Git worktree is a repo root of its own: discovery stops there and does not continue to the main checkout's store (see `vepo init`, §3.3). |
| Writes files, then searches | Read-after-write consistency: native disk, `rg` shim, and workspace-bound CLI/MCP queries reflect the written content (`observed_view: "workspace_disk"` or explicit dirty overlay). | `partial`: `rg` shim overlays dirty files (`rg_shim_parity.rs`); `vepo grep` reads the pinned Git and Delta content and never uncommitted files on disk (`grep_reads_pinned_files_despite_dirty_host`); no `observed_view`. |
| Runs `git add` and `git commit` | Staged-only content and private commits on detached `HEAD` are preserved across capture/recovery and NEVER silently dropped by a disk-only checkpoint; never mutates host `HEAD`. | `partial`: private commits in a Slot are captured (`slot_head_lease_retries_after_checkout_and_accepts_local_commit`) and their messages reach the landed commit since #31 (`git_commit_messages_made_in_a_slot_reach_the_landed_commit`). Staged entries that match the working file are captured and unstaged on release. Staged-only entries that differ are not captured: since #34 `vepo slot remove` refuses and keeps the Slot open until they are resolved or `--discard-staged` is passed ([D13](#d13) fixed; `staged_diverging_from_worktree_refuses_until_discard_staged`). |
| Creates/switches Git branches inside workspace | Isolated to the workspace's private ref namespace; never mutates shared host branches. | `partial`: a Slot has its own `HEAD`, index and refs, so host branches are untouched by branch commands. Since #35 the Slot's Git directory holds no symlinks into the host `.git`, so `git config` inside a Slot no longer changes the host repository ([D14](#d14) fixed). Git inside a leased Slot reports a detached `HEAD` (`Not currently on any branch`), not the Delta ([D10](#d10)). |
| Starts a background server/watcher | Workspace remains `active` while any child process in its process group is alive; NEVER returned to `idle_clean` or reused. | not verified |
| Crashes or exits mid-capture | Lock PID death transitions workspace to `crashed_dirty`; next access or `vepo doctor` reconciles or quarantines without data loss. | `partial`: lease and store recovery are tested (`lifecycle_chaos.rs`, `store_wal_survives_process_kill_and_gc_checkpoints_it`); `quarantined_dirty` is not used by Slots. The User Primary Workspace is quarantined before a switch saves or writes anything, so a switch killed part-way is left `quarantined_dirty` (#29, `interrupted_switch_never_saves_target_content_into_outgoing_line`). |
| Searches with `rg` or native search tool | `rg` shim overlays dirty files and falls back transparently to native `rg` for unsupported flags or out-of-workspace paths; plain POSIX tools remain natively consistent on disk. | `implemented` (`rg_shim_parity.rs`) |
| Finishes alongside sibling agents | Checkpoint/stop hooks emit bounded, deduplicated overlap and stale-assumption advisories referencing `refs/vepo/<ref>`. | `planned`: no advisories are emitted, and `refs/vepo/<ref>` mirrors are not written. |

### 4.2 Harness Capability & Hook Policy Matrix

| Harness Event | Supported Harnesses | Mode | Latency Budget | Output Channel | Status |
|---|---|---|---|---|---|
| **Session / Worktree Create** | Claude Code (`WorktreeCreate`), Codex (CLI shim) | Fail-open to native worktree if `vepo` unavailable | Reported in `vepo stats` | Directory path | `partial`: `vepo slot create --from-hook` returns a Slot. Claude Code's `WorktreeCreate` validation was reported to reject macOS Slots because their `.git` shared the host's config and history; #35 removed that sharing ([D14](#d14) fixed), but acceptance by Claude Code was not re-tested here. |
| **Transparent `rg` Shim** | All (`vepo setup rg`) | Fail-open to native `rg` on unsupported flags, `RIPGREP_CONFIG_PATH`, out-of-workspace paths (`../`, `/abs`), or non-atomic dirty overlay | <5 ms overlay check | Native `rg` stdout/stderr | `implemented` (latency budget not tested) |
| **Tool Hook (`PostToolUse` Grep)** | Claude Code, Cursor | Fail-open; async recording | <20 ms | Silent | `planned` (no assumption recording) |
| **Checkpoint / Pre-Commit / Stop** | Claude Code (`Stop` / `PreToolUse` on `git commit`), Codex (shim exit), Git `pre-commit` | Fail-open on advisories; **fail-closed** on capture failure (`quarantined_dirty`) | `hook_timeout_ms` (default 5 s) | Bounded (`max_advisory_bytes`, default 2 KiB), deduplicated per `(advisory_id, delta_id)` | `partial`: hooks call `vepo slot sync --from-hook`; no advisories; `hook_timeout_ms`/`max_advisory_bytes` unused. |
| **Session / Worktree Remove** | Claude Code (`WorktreeRemove`), Codex (shim exit) | **Fail-closed** on capture failure (`quarantined_dirty`) | Bounded capture | Silent on success; recovery path on error | `partial`: `vepo slot remove --from-hook` captures source edits and, since #31, moves ignored local files that are not disposable build output into a reported recovery folder ([D7](#d7) fixed). Since #34 staged Git entries are checked before release: entries that differ from the working file keep the Slot open unless `--discard-staged` is passed ([D13](#d13) fixed). |

### 4.3 Unified Assumption Recording & Replay Contract  (`planned`)

> **Status:** none of this section is implemented. Assumption storage and the `vepo assumptions` commands exist, but nothing records an assumption, so nothing is replayed.

One eligibility rule applies identically across CLI, `rg` shim, harness hooks, and MCP:
- **Auto-recording rule:** MUST trigger ONLY on **complete**, non-inverted, match-mode **literal/fixed-string** searches returning `0` matches (`fixed: true`, no `-v`/`--invert-match`, no `--files`, no `--limit` truncation). All other searches (`regex`, non-zero matches, `context`, `read`) are **opt-in** via `--watch` / `watch: true`. `watch: false` always suppresses recording.
- **Immutable state identity & capture replay:** Every assumption records `observed_view` and an immutable `observed_state_digest` (the `delta_id`, or `(delta_id, dirty_overlay_digest)` if observed on uncheckpointed disk). At capture time, `vepo` MUST **replay** dirty-state assumptions against the newly captured `delta_id` rather than blindly rebinding them: if the agent itself added a match before capture, the assumption is marked `invalidated_by_self` instead of falsely attached as `0 matches`.
- **Line-offset normalization:** Replay compares normalized `(path, matched_text_or_symbol)` sets so pure line-number shifts from unrelated edits do not trigger false alarms.
- **Explicit replay outcomes:** `"unchanged"` | `"changed"` | `"incomplete"` | `"unavailable"` (e.g. if original evidence was GC'd or dropped).
- **Actionable hook output:** References `refs/vepo/<ref>` so uninstructed agents can inspect siblings with plain `git show`:
  ```text
  [vepo] Warning: sibling `feat-export` modified `src/export.ts:88`, adding a match for `oldApi` (previously 0 matches). Inspect with: git show refs/vepo/feat-export:src/export.ts
  ```

---

## 5. MCP Server Reference (`vepo mcp`)

### Stdio framing and disconnects

Send one UTF-8 JSON-RPC message per line. The **16 MiB input limit** applies to the entire encoded line, including the envelope, escapes and any line ending. This affects every tool, including large edits and batches. An oversized line ends the connection with an I/O error before dispatch. For large atomic batches use `vepo edit <target> --batch <file>`. Duplicate fields in request parameters cause a JSON-RPC parse error. The smaller [live snapshot limit](#live-diagnostics) still applies.

Closing stdin normally drains outstanding calls. Keep reading stdout to completion. A transport failure signals cancellation to active virtual diagnostics and stops admission. On Unix the server detects a closed output pipe even while waiting for input or draining after EOF. After a disconnect, inspect the state of any writes before retrying. Resubmit the latest approved snapshot to start a new session.

### 5.1 Concurrency, Output, `isError` & Schema Parity
1. **Non-blocking dispatch** uses worker threads for `vepo_run`, `vepo_live`, `vepo_verify`, `vepo_check`, `vepo_team_submit` and `vepo_team_status` (and for `vepo_edit`/`vepo_batch_edit` with `submit: true`, and `vepo_status` with `wait_for_integration: true` under `vepo mcp --integrate`) so the same MCP connection can still handle reads, status, logs and cancellation. `vepo_compare` and `vepo_queue` remain planned.
2. **Per-Ref write serialization:** Concurrent writes to the same `ref` are serialized and CAS-guarded; distinct refs run concurrently. *(`partial`: `expected_delta_id`/`expected_digest` CAS on `vepo_edit`/`vepo_batch_edit`.)*
3. **Unified log retrieval** via `vepo_logs` supports tools returning `log_id`. *(`partial`)* Virtual diagnostics return bounded output inline without a `log_id`.
4. **JSON schema parity:** Machine-readable JSON Schemas (`schemas/v1/*.schema.json`) are normative; CLI `--json` and MCP return identical shapes (`schema_version: 1`). *(`planned`: `schemas/v1/interface.schema.json` defines `ErrorEnvelope`, `WorkspaceInfo` and related shapes, but no output is validated against it, and CLI and MCP shapes differ, for example `vepo_grep` returns `{ matches }` without `schema_version` or `complete`.)*
5. **`isError` mapping:** `ErrorEnvelope` failures return MCP `isError: true`. Structured domain outcomes (`CONFLICT`, `VERIFY_FAILED`, `INCONCLUSIVE`, `PARTIAL`) return `isError: false` with the domain JSON object. *(`partial`: failures return `isError: true` with a plain-text message and `structuredContent: { code, message }`, not an `ErrorEnvelope`. `code` is `STALE_READ`, `TARGET_REQUIRED` or `IMMUTABLE_TARGET` when the message starts with that name, otherwise `TOOL_ERROR`.)*
6. **Target inheritance:** Tools with an optional `delta` inherit it via `.vepo-slot-meta`, then server spawn `VEPO_DELTA`, then `VEPO_TASK`. Composition and verification require explicit input lists. Team submission requires an explicit role and ID. *(`implemented`)*
7. **Lazy read-only startup:** Global `vepo mcp` MUST NOT create `.vepo/` in non-opted-in repos. *(`partial`: startup and the read and search tools create nothing, tested in the `vepo-mcp` unit test `mcp_uninitialized_repo_grep_head_creates_no_vepo_dir`. Tools that write or run, such as `vepo_delta_create`, `vepo_edit`, `vepo_compose`, `vepo_run` and `vepo_verify`, initialise the store on first use (`ensure_writable_store`).)*

### 5.2 MCP Tool Catalog

> **Current tools.** `tools/list` returns 19 tools in one response. Use the advertised names and input schemas for calls. The design table below also includes legacy aliases and planned interfaces. For example, use `vepo_delta` with `action: "create"` to create a Delta and `vepo_team` with `action: "status"` to check a team.
>
> `vepo_batch_edit`, `vepo_check`, `vepo_compose`, `vepo_delta`, `vepo_diff`, `vepo_draft`, `vepo_edit`, `vepo_export`, `vepo_find_files`, `vepo_grep`, `vepo_live`, `vepo_read`, `vepo_resolve`, `vepo_run`, `vepo_status`, `vepo_syntax`, `vepo_team`, `vepo_variant_group`, `vepo_verify`.

| Category | Tool | Key Params | Target Kind | Returns | Status |
|---|---|---|---|---|---|
| **Discovery** | `vepo_delta_create` | `name`, `base?`, `from?`, `reuse?` | — | `{ schema_version, ref, delta_id, base_oid }` | `partial`: `force` instead of `reuse` |
| | `vepo_delta_list` | `base_oid?` | — | `{ schema_version, deltas: DeltaListItem[] }` | `partial`: no `base_oid` filter. Fails, naming the ref and its Delta ID, when a ref's Delta cannot be loaded, instead of leaving it out of the list |
| | `vepo_status` | `target_ref?` | `ReadTarget` | `StatusResult` | `partial`: reports `base_relation` and `target_relation` for all saved refs, not `StatusResult`; also takes `wait_for_integration` |
| | `vepo_diff` | `delta?`, `against?`, `ops_only?`, `integration?` | `ReadTarget` | `{ schema_version, delta_id, base_oid, observed_view, ops, patch, integration_review?, advisories }` | `partial`: `delta`, `paths` only |
| | `vepo_log` | `delta?`, `limit?`, `all_dangling?` | `ReadTarget` | `{ schema_version, entries[] }` | `implemented` |
| | `vepo_history_query` | `delta?`, `grep?`, `symbol?`, `fixed?` | `ReadTarget` | `{ schema_version, timeline[] }` | `planned` (CLI only) |
| **Read/Search** | `vepo_read` | `delta?`, `path`, `start_line?`, `end_line?`, `symbol?`, `watch?` | `ReadTarget` | `{ schema_version, delta_id, observed_view, path, content, digest, mode, binary, truncated, assumption_id? }` | `partial`: no `watch`. For every read and search tool, only a target that names neither a Delta nor a Git revision is `delta or git ref not found`; a Delta that cannot be loaded or a store query that fails is reported as itself (``cannot resolve `<target>`: <error>``), and an ambiguous Delta ID prefix as `AMBIGUOUS_TARGET` |
| | `vepo_variant_group` | `action` and [action fields](#retain-inspect-and-promote-choices-over-mcp) | guarded source or retained group | receipt, group page, ordered choices or file batch | `implemented` |
| | `vepo_grep` | `delta?`, `pattern`, `paths[]?`, `fixed?`, `ignore_case?`, `word_regexp?`, `context_lines?`, `limit?`, `watch?` | `ReadTarget` | `GrepResult` | `partial`: different names; no `watch`; not `GrepResult`. A `glob` that cannot be compiled is an error naming it (``invalid glob `<glob>`: <reason>``) |
| | `vepo_find_files` | `delta?`, `globs[]?`, `limit?` | `ReadTarget` | `{ schema_version, delta_id, observed_view, paths, complete }` | `partial`: `glob`, `query`, `max_results`. An invalid `glob` is an error naming it |
| | `vepo_find_symbol` | `delta?`, `name`, `paths[]?` | `ReadTarget` | `{ schema_version, delta_id, observed_view, matches, complete }` | `partial`: `query` instead of `name` |
| | `vepo_symbols` | `delta?`, `path` | `ReadTarget` | `{ schema_version, delta_id, observed_view, symbols }` | `implemented` (params) |
| | `vepo_context` | `delta?`, `path`, `symbol`, `watch?` | `ReadTarget` | `{ schema_version, delta_id, observed_view, symbol, body, digest, assumption_id? }` | `partial`: no `watch`; `path` is optional; also `include_def_body`, `max_refs` |
| **Diagnostics** | `vepo_syntax` | `paths`, `deltas?`, `drafts?` | Full saved IDs and/or guarded drafts | [Ordered syntax results](AGENT_DRAFTS.md#compare-syntax-before-publishing) | implemented |
| **Drafts** | `vepo_draft` | `action` and [action fields](AGENT_DRAFTS.md) | private draft | heads and optional file | implemented |
| | `vepo_splice` | `delta`, `expected_delta_id`, `edits[]` | saved Delta ref | `delta_id` | implemented |
| **Edit** | `vepo_edit` | `delta?`, `path`, `replace?`, `with?`, `all?`, `create?`, `content?`, `patch?`, `expected_digest?`, `expected_delta_id?` | `WriteTarget` | `{ schema_version, ref, delta_id, digest, op_summary }` | `partial`: no `create`, `patch`; also `submit`, `message` |
| | `vepo_batch_edit` | `delta?`, `edits[]`, `expected_delta_id?` | `WriteTarget` | `BatchEditResult` | `implemented` (params) |
| | `vepo_rm` / `vepo_mv` | `delta?`, `path` / (`src`, `dst`), `expected_delta_id?` | `WriteTarget` | `{ schema_version, ref, delta_id }` | `partial`: `from`/`to`; no `expected_delta_id` |
| | `vepo_undo` / `vepo_redo` | `delta?` | `WriteTarget` | `{ schema_version, ref, previous_delta_id, delta_id }` | `partial`: `vepo_redo` only; it follows `vepo redo` (§3.4) |
| | `vepo_rewind` | `delta?`, `to_delta_id` | `WriteTarget` | `{ schema_version, ref, previous_delta_id, delta_id }` | `partial`: `steps` instead of `to_delta_id`; refuses to pass the root, as `vepo rewind` does |
| | `vepo_drop` | `delta` *(required)*, `force?` | `WriteTarget` | `{ schema_version, dropped_ref, last_delta_id }` | `implemented` (params; `force` since #31) |
| **Combine** | `vepo_compose` | `deltas[]`, `as_ref?`, `preview?` | `ReadTarget[]` | `{ schema_version, candidate_delta_id, clean, conflicts[], advisories }` | `partial`: no `preview` |
| | `vepo_conflicts` | `delta?` | `ReadTarget` | `{ schema_version, delta_id, conflicts[] }` | `implemented` (params) |
| | `vepo_resolve` | `delta?`, `path`, `strategy` (`ConflictStrategy`), `symbol?`, `content?` | `WriteTarget` | `{ schema_version, ref, delta_id, remaining_conflicts }` | `partial`: `conflict_id`, `side`, `drop` |
| | `vepo_restack` | `delta?`, `all?`, `onto?` | `WriteTarget` | `{ schema_version, onto_oid, results[] }` | `planned` |
| **Verify/Run** | `vepo_verify` | `deltas[]`, `isolate_budget?`, `mode?`, `policy?`, `command[]?`, `test_paths[]?`, `test_ops[]?`, `test_ids[]?`, `ablate[]?`, `ablate_all?`, `allow_opaque_exit_code?`, `reruns?`, `timeout_sec?`, `async?` | `ReadTarget[]` | `Verdict` \| `CounterfactualMatrix` \| `JobHandle` | `partial`: `deltas` with either `command` and optional `isolate_budget` or `virtual_compute`. `verified` requires `status: "passed"` and `publication_eligible` is false |
| | `vepo_compare` | `deltas[]`, `cross_test?`, `test_from?`, `policy?`, `command[]?`, `timeout_sec?`, `async?` | `ReadTarget[]` | `CompareResult` \| `JobHandle` | `planned` (CLI only) |
| | `vepo_run` | `delta?`, `command[]`, `readonly[]?`, `allow_readonly_warn?`, `capture?`, `timeout_sec?`, `async?` | `WriteTarget` (if `capture`) / `ReadTarget` | `RunResult` \| `JobHandle` | `partial`: `delta`, `command`, `capture`, `readonly_paths`, [virtual diagnostics](DEPENDENCY_ISOLATION.md#virtual-diagnostics-on-linux) via `virtual` or `installation` and optional `draft_token`. Unknown arguments are rejected. |
| | `vepo_live` | `snapshot`, `jobs?` | Full saved IDs | `passed`, `events` | [Finite diagnostic](#live-diagnostics) |
| | `vepo_queue` | `deltas[]`, `policy?`, `command[]?`, `land?`, `strict?`, `allow_dependent?`, `message?`, `expected_head?`, `expected_branch?`, `async?` | `ReadTarget[]` | `QueueResult` \| `JobHandle` | `planned` (CLI only) |
| **Jobs/Logs** | `vepo_logs` | `log_id`, `offset?`, `limit?`, `stream?` | — | `{ schema_version, log_id, chunk, next_offset, eof }` | `implemented` (params). `stream` must be `stdout`, `stderr` or `combined` (the default when omitted); any other value is an error naming the three |
| | `vepo_job_status` | `job_id`, `wait_ms?` | — | `JobHandle` | `planned` |
| | `vepo_job_cancel` | `job_id` | — | `{ schema_version, job_id, cancelled }` | `planned` |
| **Assumptions** | `vepo_assumptions` | `action` (`list`\|`drop`\|`ack`), `delta?`, `assumption_id?`, `candidate_delta_id?` | `ReadTarget` | `{ schema_version, assumptions[] }` | `implemented` (params; nothing records assumptions) |
| **Git** | `vepo_land` | `delta?`, `message?`, `require_verified?`, `policy?`, `verify_cmd?`, `verdict_id?`, `expected_head?`, `expected_branch?`, `no_verify?` | `WriteTarget` | `{ schema_version, commit_oid, tree_oid, branch, advisories }` | `planned` (CLI only) |
| | `vepo_export` | `delta?`, `branch`, `force?` | `ReadTarget` | `{ schema_version, delta_id, branch, commit_oid, advisories }` | `implemented` (params; plus push/PR options). A Delta with unresolved conflicts is refused with `UNRESOLVED_CONFLICTS: ...` |

**[MCP failure isolation](AGENT_HOOKS.md#isolate-a-failing-combination).** `vepo_verify` accepts `isolate_budget` (integer 1–256) with a trusted, repeatable `command` and 2–16 distinct, resolved Delta revisions in the same repository at a common base commit. Only a full assertion failure (exit 1 with intact inputs and no detected setup or compile error) starts the search. Vepo reuses that observation and counts each additional subset attempt against the budget, starting with the unmodified base. Exit 0 means pass. Other exit codes are inconclusive.

Isolation checks root JavaScript manifest and lockfile keys against local inputs. This check does not cover workspace manifests or installed package contents. A mismatch on the full selection rejects the request. A mismatch on a subset makes that attempt inconclusive. The optional `isolation` object follows the queue failure isolation table above, omitting raw subset output and log IDs. Stale or cancelled results omit `isolation`. The full check determines `status` and `build_id`. Isolation grants no publication authority.

**[Compact integration reports](../examples/integration/README.md#reduce-response-size).** An integration plan may set `compact_reports` to `true` to reduce candidate fields. Full reports remain the default. Compact reports keep ordered names and IDs, target, profile, status, available candidate and build IDs, failure feedback, isolation summaries and passing substitutions. They omit `build_inputs` and redundant pinned ID lists. This presentation setting does not change scheduling, check identity or publication eligibility.

**[Selected computation](../examples/integration/README.md#reuse-checks-across-revisions).** Only a trusted `vepo mcp --integrate` plan can pair `trusted_selected: true` with a nonempty `selected_compute.steps` graph. This mode accepts up to 32 combinations and excludes `virtual_compute` and `isolate_budget`. Omit the top-level `command` from either compute mode. An empty array is equivalent to omission. Use absolute executables and `toolchain.binaries` paths. Vepo includes each step executable automatically. Use disjoint output roots within each step. `Observed` inputs and caller-supplied `toolchain.installation_id` are unsupported.

The optional top-level `selected_jobs` setting is valid only for trusted selected computation. An integer from 1 through 4 bounds concurrent candidate evaluations per session, capped by the number of combinations. It defaults to 1. The setting affects scheduling only. It preserves candidate ordering and step cache identity.

Native steps run on macOS and Linux with selected source and dependency artifacts. They can access the host. The operator must keep transitive tools and external symlink targets stable for the lifetime of cached results, including across MCP restarts. Steps default to `cacheable: true`. Nonempty top-level `inputs` disable step caching. Reuse requires a matching execution profile, selected inputs and dependency artifacts. Full diagnostic rows report `execution: "selected"`, `input_digest` and ordered `steps` with `compute_key`, `artifact_digest`, `status` and `exit_code`. These results neither attest to unchanged source files nor authorize publication.

**[Background isolation](../examples/integration/README.md#isolate-failing-combinations).** A trusted `vepo mcp --integrate` plan can set `isolate_budget` to 1–256 extra attempts **per failing combination**. This requires 2–16 groups and a repeatable private `command`. Compute plans cannot request isolation. The worker reuses the full assertion failure once under the same rules as `vepo_verify` and skips isolation if the combination repeats a Delta ID or requires rebasing. To keep repeated reads small, candidate rows and matching author feedback omit `observations` from the optional `isolation` object and retain all other fields. Explicit `vepo_verify` calls return the full observations. Neither interface includes raw subset output. Superseded results cannot update the replacement candidate. Commands already started can still have external effects.

The server also exposes `vepo_check`, `vepo_team_submit` and `vepo_team_status`. `vepo_run`, `vepo_check`, `vepo_verify` and `vepo_live` return `INVALID_CONFIG: ...` and run nothing when `vepo.toml` cannot be read in full (§2.1), like the CLI commands of the same names. See [Comparing edits](AGENT_HOOKS.md#comparing-edits-in-codex-code-mode) for structured results, edit submission, retry and build identity.

---

## 6. Core Schemas & Enums

> **Status:** the Rust types for these enums and shapes exist in `crates/vepo-core/src/interface.rs` and `schemas/v1/interface.schema.json`. Whether a given command emits a shape is stated in §3–§5. In short: `Verdict`, `CounterfactualMatrix` and `ExecutionMeta` are emitted by `vepo verify --json`; `WorkspaceInfo` by `vepo workspace list --json`; `Advisories` by `vepo verify --json` and `vepo land --json` (sibling `overlaps` only; `stale_assumptions` is always empty because nothing records assumptions). `ErrorEnvelope`, `GrepResult`, `JobHandle`, `QueueResult` (in this shape) and `StatusResult` are not emitted by any command today.

### 6.1 Enumerations

- **`WorkspaceClass`**: `"user_primary"` | `"private_session"`
- **`WorkspaceState`**: `"active"` | `"idle_clean"` | `"crashed_dirty"` | `"quarantined_dirty"`
- **`WorkerTier`**: `"live"` | `"warm"` | `"cold"`
- **`ObservedView`**: `"workspace_disk"` | `"bound_delta"` | `"latest_ref"` *(not emitted)*
- **`VerificationStatus`**: `"verified"` | `"counterfactual_verified"` | `"untested"` | `"stale"` | `"inconclusive"` | `"failed"` *(not emitted)*
- **`JobState`**: `"queued"` | `"running"` | `"succeeded"` | `"failed"` | `"cancelled"` *(not emitted; no async jobs)*
- **`ConflictStrategy`**: `"ours"` | `"theirs"` | `"custom"` *(not accepted; `resolve` takes a side index)*
- **`EvidenceLevel`**: `"structured_test_ids"` | `"structured_counts"` | `"exit_code_only"`
- **`AssumptionKind`**: `"grep"` | `"context"` | `"read"`
- **`AssumptionProvenance`**: `"mcp_grep"` | `"mcp_context"` | `"mcp_read"` | `"cli_grep"` | `"cli_context"` | `"cli_read"` | `"rg_shim"` | `"harness_hook"`
- **`Completeness`**: `"complete"` | `"incomplete"`
- **`ReplayOutcome`**: `"unchanged"` | `"changed"` | `"incomplete"` | `"unavailable"` | `"invalidated_by_self"` *(`invalidated_by_self` is not in the Rust enum)*
- **`StandardVerdict`**: `"passed"` | `"failed"` | `"inconclusive"`
- **`CounterfactualVerdict`**: `"reproduced_and_fixed"` | `"not_reproduced"` | `"still_failing"` | `"ablation_passed"` | `"inconclusive"`
- **`InconclusiveReason`**: `"split_ambiguous"` | `"no_test_ops"` | `"no_impl_ops"` | `"setup_or_compile_error"` | `"zero_tests_executed"` | `"opaque_exit_code"` | `"flaky_rerun"`

### 6.2 Domain Schemas

```json
// GrepResult  (planned: not emitted)
{
  "schema_version": 1,
  "delta_id": "d_4b2c...",
  "observed_view": "bound_delta",
  "matches": [{ "path": "src/auth.ts", "line": 42, "column": 10, "text": "verifyToken(tok)", "context_before": [], "context_after": [] }],
  "complete": true,
  "incomplete_reason": null,
  "assumption_id": null
}

// BatchEditInput -> BatchEditResult  (partial: MCP vepo_batch_edit)
// Input: { "edits": [{ "path": "src/a.ts", "replace": "x", "with": "y", "all": false, "expected_digest": "..." }] }
{
  "schema_version": 1,
  "ref": "fix-auth",
  "delta_id": "d_5c1a...",
  "results": [{ "path": "src/a.ts", "digest": "blake3:...", "op_summary": "decl:foo#body" }]
}

// DeltaListItem  (partial: MCP vepo_delta_list items carry name, base_oid, delta_id, ops, conflicts)
{
  "ref": "fix-auth",
  "delta_id": "d_4b2c...",
  "base_oid": "9e0fdef...",
  "parents": ["d_1001..."],
  "verification_status": "verified",
  "updated_at": "2026-12-15T06:00:00Z"
}

// Advisories (Overlap + StaleAssumption)  (partial: `verify --json` and `land --json` emit overlaps; stale_assumptions is always empty)
{
  "overlaps": [
    { "sibling_ref": "feat-export", "sibling_delta_id": "d_8a1f...", "shared_base": true, "paths": ["src/auth.ts"], "symbols": ["decl:verifyToken"] }
  ],
  "stale_assumptions": [
    {
      "assumption_id": "a_3c91...",
      "kind": "grep",
      "provenance": "rg_shim",
      "query": "oldApi",
      "scope": "src/",
      "completeness": "complete",
      "replay_outcome": "changed",
      "uncertainty_reasons": [],
      "before_summary": "0 matches",
      "after_summary": "1 match (+src/export.ts:88)",
      "introduced_by_delta_id": "d_8a1f...",
      "introduced_by_ref": "feat-export"
    }
  ]
}

// WorkspaceInfo  (partial: `vepo workspace list --json`, User Primary Workspace only; today workspace_id is "user-primary",
// owner_pid is null, deps_fingerprint is "blake3:..." and disk.unknown is true)
{
  "workspace_id": "ws_01",
  "class": "user_primary",
  "state": "active",
  "path": "/repo/.vepo/workspaces/primary",
  "bound_ref": "fix-auth",
  "bound_delta_id": "d_4b2c...",
  "owner_pid": 48210,
  "deps_fingerprint": "sha256:...",
  "readiness": "live",
  "last_used_at": "2026-12-15T06:00:00Z",
  "idle_sec": 0,
  "pending_writes": false,
  "reuse_eligible": false,
  "rss_mb": 28,
  "disk": { "logical_mb": 12.4, "physical_mb": 4.2, "shared_mb": 8.2, "unknown": false }
}

// ExecutionMeta (embedded in SwitchResult, RunResult, Verdict, CounterfactualMatrix)  (partial: in verify --json)
{
  "worker_tier": "live",
  "previous_delta_id": "d_3a10...",
  "changed_paths_count": 2,
  "reuse_reason": "same_deps_and_base",
  "deps_synced": false,
  "total_ms": 134,
  "phases_ms": { "acquire": 2, "project": 15, "deps": 0, "exec": 110, "capture": 3, "cleanup": 4 }
}

// JobHandle (retained for idle_ttl_sec after completion; result matches sync tool schema)  (planned)
{
  "schema_version": 1,
  "job_id": "job_7f21",
  "log_id": "log_7f21",
  "state": "running",
  "elapsed_ms": 1240,
  "result_kind": "Verdict",
  "result": null
}

// Conflict (supports 2+ contributors)  (planned in this shape: today `conflicts --json` emits
// { id, path, key, reason, sides: [{ delta_id, op }] })
{
  "path": "src/auth.ts",
  "symbol": "decl:verifyToken#body",
  "kind": "semantic_overlap",
  "base_snippet": "...",
  "contributors": [
    { "delta_id": "d_1111...", "ref": "agent-a", "snippet": "..." },
    { "delta_id": "d_2222...", "ref": "agent-b", "snippet": "..." }
  ]
}

// QueueResult  (partial: `vepo queue --json` emits its own report shape)
{
  "schema_version": 1,
  "pinned_base_oid": "9e0fdef...",
  "final_candidate_delta_id": "d_1111...",
  "final_tree_oid": "4a7c91e0b2...",
  "verdict_id": "v_991a...",
  "accepted": [{ "ref": "agent-a", "delta_id": "d_1111..." }],
  "rejected": [{ "ref": "agent-b", "delta_id": "d_2222...", "rejection_reason": "incompatible_with:d_1111...", "failing_check_log_id": "log_09" }],
  "landed_commit_oid": "c5cc3f7...",
  "advisories": { "overlaps": [], "stale_assumptions": [] }
}
```

### 6.3 `CounterfactualMatrix` & Verdict → Exit Code Mapping  (`partial`)

`CounterfactualMatrix` includes: `schema_version`, `verdict_id`, `mode: "counterfactual"`, `pinned_base_oid`, `pinned_delta_ids[]`, `candidate_delta_id`, `pinned_tree_oid`, `policy`, `policy_digest`, `command[]`, `deps_fingerprint`, `env_fingerprint`, `runner_mutated_inputs`, `evidence_level`, `runner_parser`, `split: { method, test_ops[], impl_ops[], regression_test_ids[] }`, `verdict`, `uncertainty_reasons[]`, `checks[]` (each with `role`, `candidate_delta_id`, `outcome`, `exit_code`, `tests_executed`, `failed_test_ids[]`, `passed_test_ids[]`, `skipped_test_ids[]`, `setup_or_compile_error`, `execution`, `log_id`), `inconclusive_reason`, and `advisories`.

| Mode | `verdict` | CLI Exit Code | Status |
|---|---|---:|---|
| `standard` | `passed` | `0` | `implemented` |
| `standard` | `failed` | `6` | `planned`: the command's own exit code is passed through |
| `standard` | `inconclusive` | `5` | `planned` |
| `counterfactual` | `reproduced_and_fixed` | `0` | `implemented` |
| `counterfactual` | `not_reproduced` \| `still_failing` \| `ablation_passed` | `6` | `implemented` |
| `counterfactual` | `inconclusive` | `5` | `implemented` |

### 6.4 `ErrorEnvelope`  (`planned`)

> **Status:** the type and schema exist; no CLI command or MCP tool emits it. CLI errors are `Error: <message>` on `stderr`; many messages start with the code name (for example `POLICY_REQUIRED: ...`), but the exit code does not follow the mapping below.

```json
{
  "schema_version": 1,
  "error": {
    "code": "STALE_READ",
    "message": "src/auth.ts changed since digest b3a9...",
    "recoverable": true,
    "hint": "Re-read src/auth.ts or pass the updated expected_digest.",
    "details": { "path": "src/auth.ts", "expected_digest": "b3a9...", "actual_digest": "f102...", "current_delta_id": "d_7e11..." }
  }
}
```

Error code → exit code mapping:
- `1`: `CAPTURE_FAILED`, `SYNC_INCOMPLETE`, `NOT_INITIALIZED`, `INTERNAL_ERROR`
- `2`: `TARGET_REQUIRED`, `IMMUTABLE_TARGET`, `AMBIGUOUS_TARGET`, `UNKNOWN_REF`, `REF_EXISTS`, `BASE_MISMATCH`, `POLICY_REQUIRED`, `UNRESOLVED_CONFLICTS`
- `3`: `CONFLICT` *(domain `stdout` for `compose`/`restack`/`switch`; `stderr` `ErrorEnvelope` otherwise)*
- `4`: `STALE_READ`, `STALE_DELTA`, `HEAD_MOVED`, `BRANCH_MOVED`
- `5`: `INCONCLUSIVE` *(domain `stdout` for `verify`/`compare`/`queue`; `stderr` `ErrorEnvelope` otherwise)*
- `7`: `LOCK_BUSY`, `DIRTY_WORKSPACE`, `TIMEOUT`, `CANCELLED`
- `125`: `SANDBOX_UNAVAILABLE`, `RUN_INFRA_ERROR`

---

## 7. Git Interoperability & Limits

| Area | Contract | Status |
|---|---|---|
| **Commit identity & hooks** | `vepo land` and `vepo export` create standard Git commits using repository/global Git `user.name`/`user.email` and run `pre-commit`/`commit-msg` hooks (overridable via `--no-verify`). | `partial`: commits use the Git identity. They are built in-process and published with `git update-ref`, so `pre-commit`/`commit-msg` hooks do **not** run; `--no-verify` does not exist. |
| **File round-trip** | Deltas preserve UTF-8 text, arbitrary binary blobs, POSIX executable bits (`0644`/`0755`), symlinks (target bytes), and valid Git paths byte-for-byte. | `partial`: executable bits are tested (`adversarial_bug5_exec_bit_and_bug6_nocapture_slot_cleanup`); full byte-for-byte round-trip across all listed kinds has no dedicated test. |
| **Unsupported in v1.0** | SHA-256 Git object formats are unsupported (`vepo init` exits `2` with a clear message). Git LFS pointers, submodules, `.gitattributes` smudge/clean filters, and GPG/SSH commit signing are not lifted semantically (handled as opaque blobs / pass-through; `vepo doctor` warns when present). | `planned`: `vepo init` does not check the object format, and `vepo doctor` does not warn about these. Gitlink (submodule) reads are tested (`phase6_gitlink_submodule_read_python_isolated_import_and_wt_shim`). |
| **Ref mirrors** | Active refs are mirrored read-only to `refs/vepo/<ref>` and deleted on `vepo drop`. | `planned`: the mirror functions exist in `vepo-git` but are never called. |

---

## 8. Compatibility & Breaking Changes vs. Pre-1.0 Surface

| Existing Command / Surface | Status in v1.0 (design) | Status today |
|---|---|---|
| `grep`, `edit`, `run`, `read`, `symbols`, `mv`, `rm` | **Breaking grammar change:** Target moves from optional leading positional arg (`vepo grep fix-auth verifyToken`) to `-t/--target` (`vepo grep -t fix-auth verifyToken`) or scoped implicit context, eliminating `/` ref-vs-path ambiguity. | `planned`: the target is still a required positional argument. |
| MCP stdio | Bounded transport | [16 MiB per incoming message](#stdio-framing-and-disconnects), including the line ending. `tools/list` returns the entire catalog in one response. |
| `queue` exit codes | **Breaking change:** Partial best-effort and strict partial refusal exit `8` (`PARTIAL`), and empty accepted set exits `6` (`VERIFY_FAILED`) — replacing pre-1.0 `3` and `1`. | `planned`: still `3` and `1`. |
| `new`, `diff`, `log`, `undo`, `rewind`, `verify`, `compose`, `resolve`, `land`, `export`, `status`, `setup`, `doctor`, `gc`, `stats`, `mcp` | **Retained** (with refinements in §3–§5). | `implemented` as commands; refinements as marked in §3–§5. |
| `fork` / `rebase` / `ls` | **Aliases** for `new --from` / `restack` / `status`. | `planned`: `fork` and `rebase` are separate commands (no `new --from`, no `restack`); `ls` lists files in a Delta, not status. |
| `open`, `try` | **Distinct convenience wrappers** (editor launch and temporary preview) — retained separately; NOT simple aliases for `switch`. | `implemented` (`open` is hidden from `--help`). |
| `slot`, `lease`, `mount`, `split`, `apply`, `op`, `merge-driver` | **Advanced / internal plumbing** (hidden under `vepo help-all`). | `partial`: `lease`, `split`, `apply` are hidden; `slot`, `mount`, `op` and `merge-driver` appear in `vepo --help`. `vepo help-all` lists every subcommand from the command tree. |

---

## 9. Hard Invariants (Normative Contract)

> **Status:** these are design invariants. Each sub-item says whether the binary upholds it today.

1. **Durability, 3-way reconciliation & complete workspace state:**  (`partial`; the [D13](#d13) violation is fixed by #34)
   - At most **one** active workspace may bind a given `ref` at a time (`LOCK_BUSY` on second bind). *(`partial`: one lease per Delta for Slots; contention exits `1`.)*
   - `idle_clean` requires zero uncaptured working-tree edits, zero staged-only Git index differences, zero uncaptured private commits ahead of `base_oid`, and zero live background child processes. *(upheld for the User Primary Workspace since #29: its state is derived from disk; staged entries and private commits make it `active`.)*
   - Capturing a workspace whose bound `ref` advanced concurrently MUST perform a **3-way semantic compose** `(bound_delta_id, current_ref_delta_id, disk_delta)` so disjoint edits both survive. *(`partial`: Slot and mount sync carry edits in both directions (tested in `slot_head_mount_holds_both_sync_directions`); since #29 `switch` composes only into a ref that descends from the workspace's Delta on the same base, and quarantines on conflict.)*
   - If capture conflicts or fails, or if staged-only index / private commit state would be lost, the workspace MUST transition to `quarantined_dirty` (or refuse with `DIRTY_WORKSPACE`), return a non-zero error, and remain intact on disk until `vepo workspace recover` or `purge-quarantined`. *(`partial`: Slot sync refuses unsafe captures with an actionable message, and Slots do not use `quarantined_dirty`. Since #29 the User Primary Workspace does: a capture conflict, a line rebased under the workspace (`BASE_CHANGED`), a failed verification, a file changed during the switch (`CHANGED_DURING_SWITCH`) or a switch killed part-way leaves it `quarantined_dirty` and intact on disk; `switch` then refuses, and only `vepo workspace recover <id> --as <new-ref>` or `purge-quarantined` proceeds. Staged-only index entries and private commits are refused with `DIRTY_WORKSPACE` (exit `1`), never captured.)*
   - An `active` workspace whose `owner_pid` is dead MUST be reclassified as `crashed_dirty` on next access or `vepo doctor`, reconciled cleanly or quarantined. *(`implemented`: since #29 the User Primary Workspace records no owner process; records with one, left by older versions, are reclassified `crashed_dirty` and must be recovered into a new ref.)*
2. **Exhaustive search completeness & workspace consistency:**  (`planned`; see guarantee 2 in §0)
   - For every supported query, `complete: true` MUST mean that the returned match set equals an exhaustive evaluation over the declared target, scope, and search semantics (covering regexes, large files, and unindexed blobs). *(`planned`: no `complete` field.)*
   - An incomplete search MUST NEVER produce authoritative absence evidence (`Assumption` recording prohibited; plain CLI warns on `stderr` when 0 matches). *(holds vacuously: nothing records assumptions; the warning is `planned`.)*
   - Transparent `rg` inside a workspace MUST reflect uncheckpointed dirty edits on disk and match native `rg` semantics, falling back to native `rg` whenever exact equivalence is not guaranteed or target paths lie outside the workspace. *(`implemented`: `rg_shim_parity.rs`.)*
3. **Execution isolation:**  (`partial`)
   - Pooled Private Session Workspaces MUST NOT leak untracked source files, staged index entries, private commits, or mutated dependency state across Deltas. *(`partial`: tested for Slots (`capture_off_isolation.rs`, `lease_refuses_to_run_after_dependency_change`, `diverged_lockfile_gets_its_own_dependencies_in_slots_and_runs`); the User Primary Workspace no longer leaks across refs (#29, `workspace_switch.rs`), and since #34 a Slot whose staged index entries differ from its working files is not released or reused ([D13](#d13) fixed; `slot_index.rs`).)*
   - Transitioning files MUST give changed files a monotonically newer `mtime` and preserve `mtime` on unchanged files. *(`implemented` for Slots: `phase2_warm_mtime_preservation_and_vepo_gc`.)*
   - Incompatible `deps_fingerprint` / `env_fingerprint` MUST synchronize or route to a compatible worker—never silently run against mismatched packages. *(`partial`: leases refuse after a dependency change (`lease_refuses_to_run_after_dependency_change`, `python_lock_changes_refuse_host_virtualenv`).)*
4. **Publication & verdict integrity:**  (`partial`)
   - `vepo land` and `vepo queue --land` MUST pin `(repo_identity, symbolic_branch_ref, head_oid)` via CAS, refuse dirty host checkouts or untracked/ignored path collisions (`DIRTY_WORKSPACE`), and report `SYNC_INCOMPLETE` if checkout sync fails after ref update. *(`partial`: queue publication disabled, CAS and dirty-host refusal on the guarded ordinary land path (see §3.6); `SYNC_INCOMPLETE` is `planned`.)*
   - `--require-verified` MUST enforce all reuse eligibility rules in §2.2 (`policy_digest`, `pinned_tree_oid`, fingerprints, `runner_mutated_inputs == false`, `min_evidence`), even when `--verdict` is explicit. *(currently refused for all verdicts, see §2.2.)*
   - `vepo queue` MUST require `--policy` or `-- <cmd...>` and MUST verify the exact final candidate before landing. *(`partial`: requires `--verify` or `-- <cmd>`; `--policy` is `planned`; verifies the final candidate.)*
5. **Zero lock-in:** Any Delta is exportable to a standard Git branch via `vepo export --branch` (refusing `--force` on any branch checked out in host or linked worktree), and host `HEAD` is never modified except by explicit `vepo land`. *(`implemented`; the refusal exits `1`. Tested in `export_pr.rs` (`export_via_daemon_refuses_dangerous_targets`) and `qa_pipelines.rs`.)*
6. **Complete GC roots & concurrent pinning:**  (`partial`)
   - `vepo gc` and automatic size-cap eviction MUST ONLY touch `idle_clean` workspaces and MUST retain all Deltas, ancestors, and blobs reachable from: (a) active, `crashed_dirty`, and `quarantined_dirty` workspaces, (b) in-flight `run`/`verify`/`compare`/`compose`/`queue` pinned IDs through completion, (c) retained `Verdict`s and their candidates, (d) unresolved conflicts and retained undo/redo ref-logs, and (e) inspectable `Assumption`s. *(`partial`: `gc` skips live leases and preserves ref tips (`gc_prunes_intermediate_ancestor_artifact_dirs_preserving_ref_tip`); it no longer crosses mount points when deleting (PR 21). `vepo gc --all` acts on every repository's pools on the machine, not only the current one.)*

---

## 10. Known defects referenced by this document

D1–D12 were reproduced on `15ebb92` in throwaway repositories during the 15 December 2026 product review. D13 and D14 were reported later in pull requests #34 and #35, which have since merged. The Fix status column is as of `d8bfccd`: a fix counts only once it is merged to `main`; work on other branches is described as in progress. Entries marked "Fixed by #29" land with that pull request.

| Id | Defect | Where | Violates | Fix status |
|---|---|---|---|---|
| <a id="d1"></a>D1 | `vepo switch` leaves the outgoing line's edits and untracked files on disk; the next switch captures them into the **wrong** Delta. The paths reset on switch are computed from the previous Delta id read before this switch's capture, so freshly captured paths are never reset, and untracked files are never removed. | `crates/vepo-cli/src/workspace_mgr.rs` (restore path set, around lines 314–322) | Guarantee 1; §3.3; §9 #1, #3 | Fixed by #29 (`workspace_switch.rs`: `switch_resets_previous_line_and_never_mixes_lines`, randomized sequence test) |
| <a id="d2"></a>D2 | `vepo switch` between Deltas with different bases leaves the workspace's Git `HEAD` at the old base; base-only files may be missing. | `workspace_mgr.rs` (seeding only on first creation, around lines 306–310) | Guarantee 1; §3.3 | Fixed by #29 (`switch_moves_head_index_and_tree_to_target_base`) |
| <a id="d3"></a>D3 | The User Primary Workspace is recorded `active` with the `switch` process as owner, so it is `crashed_dirty` immediately after every switch; `workspace stop --all` reports success without changing it. | `workspace_mgr.rs` (around lines 358–362) | §9 #1 | Fixed by #29 (`switch_leaves_workspace_in_a_truthful_state`) |
| <a id="d4"></a>D4 | `vepo workspace recover <id> --as <ref>` prints `Recovered workspace ... -> ref <ref>` but creates no ref and logs no op, and marks a workspace that still holds uncaptured files `idle_clean`. | `workspace_mgr.rs` | Guarantee 1; §9 #1, #6 | Fixed by #29 (`workspace_recover_as_saves_work_into_a_new_ref`) |
| <a id="d5"></a>D5 | `vepo status` (and `land`'s message) call a Delta "behind HEAD" whenever its base differs from HEAD, including when the base is **ahead**; following the advice (`vepo rebase`) turns a valid edit into a false conflict with exit `0` (recoverable with `vepo undo`). | `crates/vepo-cli/src/main.rs`, `Cmd::Status` (`behind_head: d.base.git_oid != head && !landed`) | §3.3 status; trust | **Fixed** by #30 (ancestry) and #32 (shallow clones report unknown; `queue --auto-rebase` only for strictly behind bases) |
| <a id="d6"></a>D6 | `vepo status` shows `0 ops` for a Delta whose open Slot holds unsaved edits, and does not list the User Primary Workspace. | `main.rs`, `Cmd::Status` | §3.3 status | **Partly fixed** by #30: unsaved Slot edits are reported (or `unknown`). Still open: the User Primary Workspace is not listed |
| <a id="d7"></a>D7 | Gitignored files in a Slot (for example `.env` or local config) are deleted on `vepo slot remove`, and on the remove/re-create a `vepo rebase` forces (`slot sync` refuses with "base changed, reopen the Slot"). No warning and no recovery copy. | Slot release path (`crates/vepo-cli/src/lease.rs`) | Guarantees 1 and 4 | **Fixed** by #31 for `slot remove` and the reopen: non-disposable local files move to a reported `.recovery-<delta>-*` folder. In-place roll forward after a rebase is still `planned` |
| <a id="d8"></a>D8 | `vepo land` commits every untracked, non-ignored file captured from a Slot, with no preview or confirmation. | `main.rs`, `Cmd::Land` | Guarantee 4 (consent, not loss) | **Fixed** by #31: preview, and consent (`--include-new`/`--yes`, or a prompt) for new files only captured from disk |
| <a id="d9"></a>D9 | `vepo drop <ref>` succeeds while a Slot with unsaved writes is open on that ref; `vepo slot remove` then fails with `delta or ref not found`, leaving the Slot stuck until `vepo undo --ref <ref>`. | `main.rs`, `Cmd::Drop` | Guarantee 1; §3.3 drop | **Fixed** by #31: refuses with exit `7`; `--force` saves to `recovered/<delta>-<time>` |
| <a id="d10"></a>D10 | Git inside a Slot reports `On branch main` whatever the Delta; private commits are captured but their messages are replaced at `land` by a `checkpoint` message. | Slot creation and `land` message | Guarantee 4; §4.1 | **Partly fixed** by #31: commit messages are kept. Still open: Git in a Slot does not show the Delta as a branch (a leased Slot now has a detached `HEAD` and reports `Not currently on any branch`) |
| <a id="d11"></a>D11 | `.vepo-slot-meta` appears as untracked in `git status` inside the User Primary Workspace (a linked worktree whose exclude file is not written). | `workspace_mgr.rs` | §1.1; guarantee 4 | Fixed by #29 (`workspace_marker_is_excluded_from_git_status`) |
| <a id="d12"></a>D12 | Any `vepo` command run inside the User Primary Workspace fails with `vepo not initialized ... (run vepo init)`, advice that would create a nested store. | Repository discovery | §4.1 | Fixed by #29 (`vepo_commands_work_inside_primary_workspace`) |
| <a id="d13"></a>D13 | A Slot can be released while its Git index holds a staged blob that differs from the working file; the next task gets clean files on disk but inherits the old index, so an unrelated commit can include both tasks' changes. | Native lease release (`crates/vepo-cli/src/lease.rs`) | Guarantees 1 and 4; §4.1; §9 #3 | **Fixed** by #34: `vepo slot remove` refuses while staged entries differ from the working files, unless `--discard-staged` (`slot_index.rs`: `staged_diverging_from_worktree_refuses_until_discard_staged`) |
| <a id="d14"></a>D14 | On macOS, a Slot's `.git/` is a directory whose `config`, `hooks`, `objects` and `packed-refs` are symlinks into the host `.git/`. `git config` inside a Slot changes the host repository's config, and Claude Code's `WorktreeCreate` hook rejects the Slot as not isolated. | `crates/vepo-project/src/mac_skeleton.rs` (Slot Git setup) | Guarantee 4; §4.1; §4.2 | **Fixed** by #35: the Slot's Git directory is private, with no symlinks into the host `.git` (`vepo-project` unit test `slot_git_status_is_clean_with_symbolic_branch_and_readable_pool_name`). Acceptance by Claude Code's `WorktreeCreate` hook was not re-tested |

---

## Appendix A. CLI surface status (machine-checked)

This table is the contract the drift check enforces. `crates/vepo-cli/tests/spec_surface.rs` runs `vepo <command> --help` for every row (it runs in CI under `cargo nextest run --workspace`; the docs-only skip in `.github/workflows/ci.yml` does not apply to changes to this file):

- `implemented` / `partial`: the command must exist and the `Options:` section of its `--help` (stdout only) must declare every flag in the Flags column, on an option line or as a visible alias. A flag mentioned only in descriptions or the about text does not count. Removing a flag or command the spec says exists fails the test.
- `planned` with flags: the command's `--help` must **not** declare those flags. Shipping one without updating this table fails the test.
- `planned` without flags: the command must not exist.

Only flags this spec names are listed; the binary has more (see each command's `--help`). Positional arguments are not checked.

<!-- spec-surface:begin -->
| Command | Flags | Status | Notes |
|---|---|---|---|
| `vepo` | `--repo`, `-C` | implemented | Global repository root (spec's `--repo <path>`). |
| `vepo` | `--quiet`, `-q`, `--no-color` | planned | Global flags in §3.1. |
| `vepo init` | `--detect` | implemented | |
| `vepo new` | `--base`, `--force`, `--json` | implemented | |
| `vepo new` | `--from`, `--reuse`, `--switch` | planned | `vepo fork <from> <to>` covers `--from`. |
| `vepo fork` | `--force`, `--expected-delta-id`, `--json` | implemented | `--force` applies only to one unguarded destination. |
| `vepo fork` | `--variants` | implemented | Requires `--expected-delta-id`. Supply fresh names and edits as JSON instead of positional destinations. |
| `vepo fork` | `--retain-group` | implemented | Store guarded alternatives without creating refs. |
| `vepo variant-group list` | `--after`, `--limit`, `--json` | implemented | Recover retained group IDs. |
| `vepo variant-group show` | `--json` | implemented | Inspect retained names and IDs. |
| `vepo variant-group read` | `--json` | implemented | Read one file from a retained choice. |
| `vepo variant-group read-batch` | `--name` (repeatable) | implemented | Read the same paths across retained choices in one JSON response. |
| `vepo variant-group compare` | `--name` (repeatable) | implemented | Compare retained alternatives on private workers with an explicit command after `--`. |
| `vepo variant-group promote` | `--from`, `--expected-delta-id`, `--as`, `--json` | implemented | Create active refs for selected choices. |
| `vepo variant-group drop` | `--json` | implemented | Release unpromoted choices. |
| `vepo switch` | `--detached`, `--create`, `--save-as`, `--json` | partial | D1–D4, D11, D12 fixed by #29; refusals exit 1, no dependency sync. |
| `vepo status` | `--json`, `--target-ref`, `--watch-target`, `--summary` | partial | Base relation by ancestry and unsaved Slot edits since #30; missing workspaces, advisories, verification status. |
| `vepo status` | `--all` | planned | |
| `vepo drop` | `--force` | implemented | Refuses (exit 7) with unsaved Slot work; `--force` saves it to `recovered/<delta>-<time>` (#31). Refuses (exit 7) for the ref the User Primary Workspace holds unsaved work for (#29). |
| `vepo workspace path` | | implemented | |
| `vepo workspace list` | `--json` | partial | User Primary Workspace only; state derived live (#29). |
| `vepo workspace stop` | `--all` | partial | Skips the User Primary Workspace (no daemon). |
| `vepo workspace recover` | `--as` | partial | Saves into the ref (#29); refuses staged entries and private commits. |
| `vepo workspace purge-quarantined` | | implemented | |
| `vepo syntax` | `--delta`, `--draft`, `--json` | implemented | [Syntax only](AGENT_DRAFTS.md#compare-syntax-before-publishing). Accepts one or more paths. |
| `vepo read` | `--lines`, `--symbol`, `--json` | partial | Target is positional. `--json` returns `delta_id`, `path`, `content`, `executable`. |
| `vepo read` | `--target`, `-t`, `--watch` | planned | |
| `vepo read-batch` | `--delta` | implemented | Repeat the flag for multiple full saved IDs. Always returns JSON on success. |
| `vepo grep` | `--json` | partial | Exit codes 0/1/2 and `GrepResult` `--json` implemented. |
| `vepo grep` | `--target`, `-t`, `--path`, `--fixed`, `-i`, `-w`, `--limit`, `--watch`, `--context` | planned | Spec's `-C <n>` collides with the global `-C, --repo`. |
| `vepo find-files` | | planned | `vepo ls <target> [dir]` lists files. |
| `vepo find-symbol` | | planned | `vepo grep <target> <name> --def`. |
| `vepo symbols` | | partial | Target is positional. A missing file is an error. |
| `vepo symbols` | `--target`, `-t` | planned | |
| `vepo context` | | planned | MCP `vepo_context` exists. |
| `vepo edit` | `--replace`, `--with`, `--all` | partial | Target is positional; also `--file`, `--stdin`, `--batch`. |
| `vepo edit` | `--json` | implemented | Returns the input and saved revision IDs for one edit or batch. |
| `vepo edit` | `--expected-digest`, `--expected-delta-id` | implemented | For batches put `expected_digest` on each item. |
| `vepo edit` | `--target`, `-t`, `--create`, `--content`, `--patch` | planned | |
| `vepo batch-edit` | | planned | `vepo edit --batch` and MCP `vepo_batch_edit` exist. Both check a supplied Delta ID once and each item’s digest against the result of preceding items. A failed precondition rejects the whole batch. |
| `vepo mv` | | partial | Target is positional. |
| `vepo mv` | `--target`, `-t`, `--expected-delta` | planned | |
| `vepo rm` | | partial | Target is positional. |
| `vepo rm` | `--target`, `-t`, `--expected-delta` | planned | |
| `vepo diff` | `--ops-only`, `--integration` | partial | Target required; no advisories. |
| `vepo diff` | `--against` | planned | |
| `vepo log` | `--limit` | partial | Target required. |
| `vepo log` | `--all-dangling` | planned | MCP `vepo_log` has `all_dangling`. |
| `vepo history-query` | `--grep`, `--fixed` | partial | First-parent ancestry only. |
| `vepo history-query` | `--symbol` | planned | |
| `vepo undo` | | partial | Op-log based (`[op_id] --ref`), not `[write_target]`. |
| `vepo redo` | | partial | Ref required; a Delta ID exits 2 (`IMMUTABLE_TARGET`). Returns to where the last `rewind`/`undo` moved the ref from. |
| `vepo rewind` | `--steps` | partial | Steps back N, not to a `<delta_id>`. Refuses to pass the root (exit 1); a Delta ID exits 2 (`IMMUTABLE_TARGET`). |
| `vepo assumptions list` | | partial | Nothing records assumptions; a note on stderr says so. |
| `vepo assumptions drop` | | implemented | |
| `vepo assumptions ack` | `--for` | implemented | |
| `vepo logs` | `--offset`, `--limit`, `--stream` | implemented | `--stream` takes `stdout`, `stderr` or `combined`; another value exits 2. |
| `vepo live` | `--jobs`, `--artifact-dir` | implemented | Foreground diagnostics only. Artifact sharing is experimental on Linux. |
| `vepo run` | `--readonly`, `--no-capture`, `--virtual`, `--installation`, `--draft-token` | partial | Target is positional; infra errors exit 1, not 125. |
| `vepo run` | `--target`, `-t`, `--allow-readonly-warn`, `--timeout` | planned | |
| `vepo verify` | `--mode`, `--policy`, `--test-paths`, `--test-ops`, `--test-ids`, `--ablate`, `--ablate-all`, `--allow-opaque-exit-code` | partial | Standard mode passes the command's exit code through. An unknown `--mode` exits 2. |
| `vepo verify` | `--reruns`, `--timeout` | planned | |
| `vepo compare` | `--cross-test`, `--test-from`, `--policy` | partial | Exits 0 once it runs. An unknown `--policy`, or one with no command when none is given, fails first with `POLICY_REQUIRED` (exit 1), as in `verify`. |
| `vepo experiment` | `--budget`, `--jobs`, `--probe`, `--cases` | implemented | [Diagnostic JSON and regression replay](EXPERIMENT.md). |
| `vepo compare` | `--timeout` | planned | |
| `vepo compose` | `--as`, `--json` | partial | Conflicts exit 0 (2 with `--fail-on-conflict`), not 3. |
| `vepo compose` | `--preview` | planned | Omitting `--as` previews. |
| `vepo conflicts` | | implemented | Target required. |
| `vepo resolve` | | partial | Grammar is `<target> <conflict_id> --side N \| --drop`. |
| `vepo resolve` | `--ours`, `--theirs`, `--file`, `--stdin`, `--symbol` | planned | |
| `vepo restack` | | planned | `vepo rebase <target> --onto <rev>` re-anchors one Delta. |
| `vepo rebase` | `--onto`, `--force`, `--expected-delta-id`, `--landed`, `--json` | implemented | The ref guard applies even with `--force` or an unchanged base. `--landed` requires the guard, excludes `--force` and preserves the child's tree. |
| `vepo queue` | `--jobs`, `--strict`, `--isolate-budget` | partial | Diagnostic-only queue evaluation (`--land`, `--message`, `--delete` removed). Diagnostics can exit 1 or 3. |
| `vepo queue` | `--land`, `--message`, `--delete`, `--policy`, `--expected-head`, `--expected-branch`, `--allow-dependent` | planned | |
| `vepo land` | `--message`, `--require-verified`, `--verify-cmd`, `--expected-head`, `--expected-branch`, `--expected-delta-id`, `--verified-input` | partial | Fresh inline source check only (`--policy` and `--verdict` removed). |
| `vepo land` | `--include-new`, `--yes` | implemented | Not in the design; consent for new files captured from disk (#31). |
| `vepo land` | `--policy`, `--verdict`, `--no-verify` | planned | |
| `vepo export` | `--branch`, `--force` | partial | Checked-out branch refusal exits 1, not 7. A conflicted Delta is refused with `UNRESOLVED_CONFLICTS` (exit 1). |
| `vepo setup` | `--global`, `--uninstall` | implemented | Uninstalling the Codex entries restores `~/.codex/config.toml` byte for byte. |
| `vepo doctor` | | partial | Does not report the User Primary Workspace or incomplete land syncs. |
| `vepo stats` | `--since`, `--repo-only`, `--all`, `--json`, `--compare`, `--build` | implemented | See §3.7 for repository scope. |
| `vepo gc` | `--dry-run` | partial | Sweeps caches and artifact dirs; no per-class accounting. |
| `vepo mcp` | | partial | See §5. |
| `vepo open` | | implemented | Hidden from `--help`. |
| `vepo try` | | implemented | Exits with the command's code, or 128 + signal when a signal killed it (also `vepo serve`). |
| `vepo slot create` | | implemented | Not in the design; the README's main workflow. |
| `vepo merge-driver` | | implemented | |
<!-- spec-surface:end -->

### Experimental Linux team sessions

Start one foreground `vepo team watch plan.json --jobs 2` in the shared repository. Create each named role with `vepo new`. Use `vepo edit ROLE PATH --stdin --submit` to save and submit in one call. An edit remains saved if submission fails. Inspect team status and resubmit that ID instead of repeating the edit. For multi-edit work use regular guarded edits, then `vepo team submit ROLE FULL_ID` from that repository. When working remotely, SSH into the same account and repository. Only a ref name and expected ID need to cross the connection at submission. Authoring and execution use one object store.

```json
{"base":"FULL_GIT_COMMIT","roles":{"impl":["src/app.py"],"alt":["src/app.py"],"tests":["tests/test_app.py"]},"checks":[{"key":"main","inputs":["impl","tests"],"argv":["python3","-m","unittest","discover","tests"]},{"key":"alternative","inputs":["alt","tests"],"argv":["python3","-m","unittest","discover","tests"]}]}
```

The plan is trusted. Roles are named refs with exact path allowlists. Competing roles can own the same path in separate checks. Submissions freeze the current head. Further authoring leaves that selection unchanged until resubmission. Each changed set of ready checks feeds a complete generation into Live. A late result for superseded work earns no credit. Identical running checks can follow the new generation. Completed checks can run again.

`vepo team status` returns current selections, ready keys and per-check feedback, including attempt IDs and output tails. The watcher writes full Live JSON events to stdout. `vepo team approve KEY ATTEMPT --as NAME` saves only the exact current passing check as a fresh local ref. It cannot replace another ref, publish, or certify other checks. `vepo team retry` requests another generation.

For an explicitly fixed build, set top-level `artifact_dir` and use the first check as the producer under the artifact rules above. Every consumer must begin with its roles. The watcher holds that build in memory across consumer changes. Restart to change producer inputs. Test only changes for which that exact build is intended. If consumer changes might affect compilation, build independently.

Sessions are local to one trusted Linux user. Path assignment is a coordination guard. Anyone with direct access to that account can use the CLI or change refs. Keep diagnostics private. SIGINT retires the watcher and its workers. Saved refs and edits survive. Restart and resubmit to rebuild selections and results.
