# Vepo Interface Specification (API Reference — v1.0-rc2)

> **Status:** Release Candidate 2 (`schema_version: 1`). Normative reference for the `vepo` CLI, transparent workspace/hook layer, and MCP server (`vepo mcp`). Defines external contracts, schemas, exit codes, and invariants—not internal implementation details.
>
> **Five Release Guarantees:** (1) No acknowledged user work can disappear. (2) No incomplete search can establish absence. (3) No unverified tree can be published as verified. (4) No ordinary agent workflow requires awareness of `vepo` to remain correct. (5) Every claimed performance advantage is measurable through observable, equivalent outcomes.

---

## 1. Conceptual Model & Vocabulary

`vepo` separates **lines of work** (`Ref` → immutable `Delta`) from **execution directories** (`Workspace`). Users and agents work with refs and ordinary tools (`git`, `rg`, editors, test runners); workspaces are managed automatically.

### 1.1 Core Entities

| Entity | Format | Mutability | Description |
|---|---|---|---|
| **BaseCommit** | Git OID (40-hex SHA-1; SHA-256 repos unsupported in v1.0, see §7) | Immutable | The Git commit a Delta is anchored to. |
| **Delta** | `delta_id` (`d_<blake3>`, 64-hex; unambiguous ≥8-char prefix accepted on input) | Immutable | Content-addressed DAG node: parent `delta_id`s, `base_oid`, projected `tree_oid`, unresolved `conflicts[]` (if any), and ordered operations. |
| **Ref** | Valid Git ref name under `refs/vepo/<ref>` (`git check-ref-format`; no D/F collisions like `feat` + `feat/sub`; cannot start with `d_` followed by ≥8 hex chars) | Mutable | Named pointer to a `delta_id`. Mirrored read-only into Git as `refs/vepo/<ref>`. Metadata and workspace keys MUST preserve full ref identity without lossy `/` → `_` normalization. |
| **Workspace** | Managed POSIX directory path | Lifecycle-managed | Exclusive native directory bound via `.vepo-slot-meta`. Classes: **User Primary Workspace** (one per repo, switchable via `vepo switch`) and **Private Session Workspace** (one per concurrent agent/command, never retargeted by `vepo switch`). States: `active` \| `idle_clean` \| `crashed_dirty` \| `quarantined_dirty`. |
| **`.vepo-slot-meta`** | Managed file at workspace root | Managed | Identifies owning repo, workspace ID, and bound ref/delta. Always excluded from Delta capture and Git status. |
| **ObservedView** | `"workspace_disk"` \| `"bound_delta"` \| `"latest_ref"` | Per-call | Identifies which state a query or read observed (native disk with uncheckpointed edits, the workspace's bound immutable Delta, or the latest ref tip). |
| **Assumption** | `assumption_id` (`a_<blake3>`) | Immutable | Recorded exact query (`grep`, `context`, or explicit `read`) with `provenance`, `completeness`, `observed_view`, immutable `observed_state_digest`, scope, options, and line-offset-normalized result digest. |
| **VerificationPolicy** | Named section `[verify.<name>]` in `vepo.toml` with immutable `policy_digest` | Repo config | Defines command(s), `mode` (`standard` \| `counterfactual`), minimum `evidence_level`, `history_sensitive` flag, and timeout/rerun rules. |
| **Verdict** | `verdict_id` (`v_<blake3>`) | Immutable | Pinned execution evidence bound to `(candidate_delta_id, pinned_delta_ids[], pinned_tree_oid, pinned_base_oid, policy_digest, deps_fingerprint, env_fingerprint, evidence_level, runner_mutated_inputs)`. |

### 1.2 Target Grammar & Scoped Resolution

Commands distinguish **read targets** from **write targets**:

- **`ReadTarget` (`<ref> | <delta_id>`)**: Non-mutating commands (`read`, `grep`, `symbols`, `find-files`, `find-symbol`, `context`, `diff`, `log`, `history-query`, `verify`, `compare`, `compose`, `conflicts`, `export`, `run --no-capture`).
- **`WriteTarget` (`<ref>` only)**: Ref-mutating commands (`edit`, `batch-edit`, `mv`, `rm`, `undo`, `redo`, `rewind`, `resolve`, `restack`, `land`, `drop`, `run` with capture, and `switch` without `--detached`). Passing a bare `delta_id` exits `2` (`IMMUTABLE_TARGET`) with hint: `vepo new <ref> --from <delta_id>`.

#### Positional vs. Flag Disambiguation
- Commands taking file paths or search patterns (`read`, `grep`, `symbols`, `find-files`, `find-symbol`, `context`, `edit`, `batch-edit`, `mv`, `rm`, `run`) take target via **`-t, --target <target>`** (never an optional leading positional arg, preventing ambiguity when refs contain `/`). *(Breaking change from pre-1.0 positional syntax; see §8.)*
- Commands without leading path arguments (`diff`, `log`, `undo`, `redo`, `rewind`, `land`, `export`, `restack`, `drop`, `switch`, `conflicts`) accept `[target]` positionally or via `-t, --target`.
- Flags accepting either a vepo target or Git revision (`--against`, `--onto`) support explicit prefixes **`ref:<name>`**, **`id:<delta_id>`**, and **`git:<rev>`**. Unprefixed values check vepo refs, then `delta_id` prefixes, then Git revisions; ambiguity exits `2` (`AMBIGUOUS_TARGET`).

#### Scoped Implicit Context (When Target Is Omitted)
Resolved strictly from local, isolated context in this exact order:
1. Explicit CLI flag/argument (`-t/--target` or positional).
2. Workspace binding: `.vepo-slot-meta` in `cwd` or its nearest ancestor directory (works from any nested subdirectory).
3. Process environment: `VEPO_DELTA` (shell-scoped; isolated to the current process/subshell).
4. Unresolved: exit `2` (`TARGET_REQUIRED`) listing active refs.

> **Exception:** Destructive `vepo drop` / `vepo_drop` NEVER inherits an implicit target; `<ref>` is always required.
>
> **Normative concurrency rule:** `vepo` MUST NOT store a repo-wide mutable "current ref" pointer on disk.

---

## 2. Configuration, Fingerprints & Environment Reference

### 2.1 Configuration Files & Precedence

Precedence (highest to lowest): `CLI flags > env vars > .vepo/config.toml > ~/.config/vepo/config.toml > vepo.toml > defaults`.

#### Tracked repository config: `vepo.toml` (at repo root)
```toml
schema_version = 1
default_base = "main"
writable_deps = false
readonly_paths = []
sync_files = []
setup_cmd = []

[env]
NODE_ENV = "test"

[verify.default]
mode = "standard"                      # standard | counterfactual
command = ["pytest", "-q"]
min_evidence = "structured_test_ids"   # structured_test_ids | structured_counts | exit_code_only
history_sensitive = false              # if true, Verdict reuse requires matching pinned_base_oid
reruns_on_flaky = 1
timeout_sec = 300
```

#### Local / user overrides: `.vepo/config.toml` or `~/.config/vepo/config.toml`
```toml
schema_version = 1

[workspace]
idle_ttl_sec = 1800                    # idle_clean worker retention before auto-reclaim
max_idle_workers = 4
max_idle_rss_mb = 512                  # per-worker soft RSS budget
max_aggregate_idle_rss_mb = 1536       # aggregate idle worker RSS budget across repo
max_workspace_disk_mb = 4096           # aggregate idle workspace disk budget
index_prewarm = "interactive_only"     # always | interactive_only | never

[hooks]
counterfactual_on_checkpoint = false   # opt-in automatic counterfactual check on hooks
max_advisory_bytes = 2048
hook_timeout_ms = 5000
```

### 2.2 Verification Input Identity & Reuse Eligibility

A `Verdict` may be reused for `--require-verified` ONLY when **all** of the following match:
1. **`policy_digest`**: Immutable SHA-256 of `(command, mode, min_evidence, history_sensitive, timeout_sec, runner_config)` — changing a policy's command or `min_evidence` automatically invalidates older verdicts.
2. **`pinned_tree_oid`**: Exact equality with `commit_tree_oid` being published.
3. **`pinned_base_oid`**: Must match destination `HEAD` when `history_sensitive = true` (or when `base_oid` changed and equivalence is unknown).
4. **`deps_fingerprint`**: Hash of all root **and nested workspace** lockfiles/manifests (`Cargo.lock`, `Cargo.toml`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `package-lock.json`, `yarn.lock`, `package.json`, `pyproject.toml`, `uv.lock`, `go.sum`, `Gemfile.lock`, etc.), `setup_cmd`, `writable_deps`, and installed dependency-tree digest when dependencies are mutable. If installed dependencies were mutated out-of-band (`deps_mutable_dirty: true`), equivalence is **unknown** and reuse is refused.
5. **`env_fingerprint`**: Hash of declared `[env]` entries in `vepo.toml`, `OS`/`ARCH`, and detected toolchain versions for the command. Explicitly **excludes** volatile shell variables (`PWD`, `OLDPWD`, `SHLVL`, `TERM`, `VEPO_DELTA`, `TMPDIR`, `SSH_AUTH_SOCK`).
6. **`runner_mutated_inputs == false`**: If the test runner modified tracked source or test files during verification, the verdict is ineligible for reuse.
7. **Evidence eligibility:** `evidence_level` MUST meet or exceed the policy's `min_evidence`. Passing `--verdict <verdict_id>` selects which verdict to validate—it NEVER bypasses validity requirements (1)–(7).

### 2.3 Environment Variables

| Variable | Scope | Effect |
|---|---|---|
| `VEPO_DELTA` | Process | Scoped default target when outside a bound workspace and no explicit target is passed. |
| `VEPO_REPO` | Process | Explicit repository root override (same as `--repo`). |
| `VEPO_BASE` | Process | Default base Git revision override for `vepo new`. |
| `VEPO_DATA_DIR` | Process | Override local store/workspace root directory. |
| `VEPO_EVENTS=off` | Process | Disables local `vepo stats` telemetry event recording. |
| `VEPO_NO_HOOKS=1` / `VEPO_NO_SHIM=1` | Process | Disables `vepo` harness hooks and shims for the current process. |
| `VEPO_NO_RG_SHIM=1` | Process | Forces transparent `rg` shim to exec native `rg` directly. |

---

## 3. CLI Reference

### 3.1 Global Flags & Output Stream Rules

| Flag | Description |
|---|---|
| `--json` | Machine-readable JSON output with `"schema_version": 1`. |
| `--repo <path>` | Explicit repository root. |
| `-q, --quiet` | Suppress non-essential diagnostics. |
| `--no-color` | Disable ANSI formatting. |

**JSON stream contract:**
- Commands with a structured domain outcome (`0` OK, `3` CONFLICT on `compose`/`restack`/`switch`, `5` INCONCLUSIVE on `verify`/`compare`/`queue`, `6` VERIFY_FAILED on `verify`/`compare`/`queue`, `8` PARTIAL on `queue`) emit their **domain JSON object on `stdout`** when `--json` is set.
- `vepo grep --json` emits `GrepResult` on **`stdout`** for both exit `0` (matches) and exit `1` (0 matches); exit `2` emits `ErrorEnvelope` on `stderr`.
- `vepo run --json` emits `RunResult` on **`stdout`** for *any* child exit code (`0`–`255`, including `125` — distinguished by `RunResult.child_exit_code` vs. `ErrorEnvelope` on `stderr` when `vepo` itself fails with exit `125`).
- All other non-zero errors (`1`, `2`, `4`, `7`, `125`, or `3`/`5` on commands without a domain payload) emit `ErrorEnvelope` on **`stderr`**.

### 3.2 Exit Codes

| Code | Name | Meaning |
|---:|---|---|
| `0` | `OK` | Operation succeeded (and verification passed, if applicable). |
| `1` | `ERROR` | Fatal/unexpected runtime, I/O, or capture failure (`CAPTURE_FAILED`, `NOT_INITIALIZED`, `INTERNAL_ERROR`). |
| `2` | `USAGE` | Invalid arguments, `TARGET_REQUIRED`, `IMMUTABLE_TARGET`, `AMBIGUOUS_TARGET`, `UNKNOWN_REF`, `REF_EXISTS`, `BASE_MISMATCH`, `POLICY_REQUIRED`, `UNRESOLVED_CONFLICTS`. |
| `3` | `CONFLICT` | Semantic or textual merge conflict; state preserved for resolution. |
| `4` | `STALE` | Optimistic CAS mismatch (`STALE_READ`, `STALE_DELTA`, `HEAD_MOVED`, `BRANCH_MOVED`). |
| `5` | `INCONCLUSIVE` | Verification could not determine pass/fail (0 tests / skipped / setup or compile error / opaque runner / flaky). |
| `6` | `VERIFY_FAILED` | Verification ran cleanly and failed (`not_reproduced`, `still_failing`, `ablation_passed`, failed `standard`/`compare`/`queue` check). |
| `7` | `RETRYABLE` | Transient/contention condition (`LOCK_BUSY`, `DIRTY_WORKSPACE`, `TIMEOUT`, `CANCELLED`). |
| `8` | `PARTIAL` | Partial subset accepted (`vepo queue` best-effort or `--strict` partial refusal; see §3.6 outcome table). |
| `125` | `RUN_INFRA_ERROR` | `vepo run` failed in `vepo` itself before/after child execution (mirrors `docker run` / `timeout`). |

> **Command-specific overrides:**
> - **`vepo grep`**: `0` = ≥1 match, `1` = 0 matches, `2` = error (matches `rg` / `git grep`). If `complete == false` and 0 matches were found, plain CLI MUST print an explicit warning to `stderr` (`[vepo] warning: search incomplete (<reason>); absence not proven`).
> - **`vepo run`**: Passes through the child process's exit code verbatim; `vepo` infrastructure/usage errors exit `125` (with `ErrorEnvelope` on `stderr` under `--json`).

---

### 3.3 Lifecycle & Workspace Commands

#### `vepo init`
Opts the current Git repository into `vepo`. Creates `.vepo/` without modifying host `HEAD` or tracked files.

#### `vepo new <ref> [--base <git-rev>] [--from <read_target>] [--reuse] [--switch]`
Creates `<ref>` without materializing a directory (checkout-free).
- `--from <read_target>`: Static fork—creates an independent ref whose initial `delta_id` equals `<read_target>`.
- If `<ref>` already exists: exits `2` (`REF_EXISTS`) unless `--reuse` is passed with no conflicting `--base`/`--from`; passing `--reuse` with a contradictory `--base` MUST exit `2` (`BASE_MISMATCH`).

#### `vepo switch (<write_target> | --detached <delta_id>) [--create] [--save-as <ref>]`
Manages and repoints the **User Primary Workspace**—a dedicated managed directory (e.g., `.vepo/workspaces/primary`), **never the host checkout**.
- **Creation & discovery:** On first use, creates the User Primary Workspace and prints its path on `stdout` (`SwitchResult` under `--json`). `vepo workspace path` prints it at any time.
- **Workspace Git state:** The workspace owns a private Git index and private detached `HEAD`. Initially `private HEAD == base_oid`. If the user runs `git add` (staged-only content differing from disk) or `git commit` (private commits ahead of `base_oid`), `vepo switch` MUST preserve that state or refuse with `DIRTY_WORKSPACE` (exit `7`)—it MUST NEVER silently discard staged-only index changes or private commits (§9 #1).
- **Ownership & lock:** Exclusive lock on User Primary Workspace; concurrent `vepo` operations exit `7` (`LOCK_BUSY`). NEVER retargets Private Session Workspaces.
- **Outgoing capture & detached edits:** Captures working-tree edits into outgoing ref via 3-way semantic capture (§9 #1). Switching away from a `--detached` workspace with dirty edits requires `--save-as <ref>` or exits `7` (`DIRTY_WORKSPACE`).
- **Build caches vs. source files:** Untracked non-ignored source files are captured into the outgoing ref and removed on switch. Gitignored incremental build caches (`target/`, `.next/`, `.pytest_cache/`) are preserved across `vepo switch` in the User Primary Workspace.
- **Lockfile / dependency change:** Synchronizes dependencies when `deps_fingerprint` changes (reporting `deps_synced: true` and phase timings in `--json`).
- **`mtime` contract:** Changed files (including rewinds) MUST receive a monotonically newer `mtime`. Unchanged files MUST preserve their existing `mtime`.

#### `vepo status [--all]`
Checkout-free cockpit returning `StatusResult`: active refs, `delta_id`s, `base_oid` drift, `workspaces[]`, `advisories`, and per-ref `verification_status`.

#### `vepo drop <ref> [--force]`
Deletes `<ref>` and its `refs/vepo/<ref>` mirror. `<ref>` is always required (never inherited). Immutable Deltas remain inspectable via `vepo log --all-dangling` until `vepo gc`. Refuses with exit `7` (`DIRTY_WORKSPACE`) if bound to a workspace with uncaptured edits, staged-only index changes, or uncaptured private commits unless `--force` is passed.

#### `vepo workspace <path | list | stop [--all] | recover <id> [--as <ref>] | purge-quarantined <id>>`
- `path`: Prints the User Primary Workspace path (exit `2` if not created yet).
- `list`: Lists all workspaces (`active`, `idle_clean`, `crashed_dirty`, `quarantined_dirty`) with PID, bound ref, readiness, last use, idle duration, pending writes, reuse eligibility, RSS, and disk accounting.
- `stop [--all]`: Gracefully stops idle resident worker daemons (or all non-active daemons).
- `recover <id> [--as <ref>]`: Captures/exports working tree, staged index entries, and private commits from a `quarantined_dirty` or `crashed_dirty` workspace into `<ref>` and transitions it to `idle_clean`.
- `purge-quarantined <id>`: Explicitly discards a `quarantined_dirty` workspace.

---

### 3.4 Inspection, Direct Editing, Integration Review & History (Checkout-Free)

All commands in this section are normatively **checkout-free**. Every read/search response includes `observed_view` (`"bound_delta"` | `"latest_ref"` | `"workspace_disk"`).

| Command | Signature | Notes |
|---|---|---|
| `read` | `vepo read [-t <read_target>] <path> [--lines <start:end>] [--symbol <name>] [--watch]` | Prints file or symbol content; `--json` includes `digest`, `observed_view`, `binary`, `mode`, `symlink_target?`. |
| `grep` | `vepo grep [-t <read_target>] <pattern> [--path <glob>...] [--fixed] [-i] [-w] [-C <n>] [--limit <n>] [--watch]` | Exit `0`/`1`/`2` (§3.2). Rust `regex` dialect; skips binary/invalid-UTF-8 by default; does not follow symlinks; respects `.gitignore`. `complete: true` guarantees exhaustive equivalence (§9 #2). |
| `find-files` | `vepo find-files [-t <read_target>] [--glob <pattern>...] [--limit <n>]` | Lists paths in Delta view. |
| `find-symbol` | `vepo find-symbol [-t <read_target>] <name> [--path <glob>...]` | Locates symbol definitions across the Delta. |
| `symbols` | `vepo symbols [-t <read_target>] <path>` | Lists Tree-sitter declarations and semantic keys. |
| `context` | `vepo context [-t <read_target>] <path> <symbol> [--watch]` | Prints declaration body + digest. |
| `edit` | `vepo edit [-t <write_target>] <path> (--replace <old> --with <new> [--all] \| --create --content <text> \| --patch <file>) [--expected-digest <hex>] [--expected-delta <id>]` | `--replace` requires a unique match unless `--all` is passed (exit `2` on 0 or >1 matches). Preserves file mode; refuses binary files unless `--patch` is binary-safe. Exit `4` on CAS mismatch. |
| `batch-edit` | `vepo batch-edit [-t <write_target>] --stdin [--expected-delta <id>]` | Atomic multi-file JSON edit batch (`BatchEditInput` → `BatchEditResult`). |
| `mv` / `rm` | `vepo mv [-t <write_target>] <src> <dst> [--expected-delta <id>]` / `vepo rm [-t <write_target>] <path> [--expected-delta <id>]` | Atomic rename/removal preserving executable mode and symlink targets. |
| `diff` | `vepo diff [read_target] [--ops-only] [--integration] [--against <ref:\|id:\|git:>]` | `--integration` (for multi-parent Deltas) shows per-parent provenance: which parent edits were retained, altered, dropped, or ambiguously combined. Always includes `advisories`. |
| `log` | `vepo log [read_target] [--limit <n>] [--all-dangling]` | Ancestry with immutable IDs. `--all-dangling` discovers dropped refs before `gc`. |
| `history-query` | `vepo history-query [read_target] (--grep <pattern> \| --symbol <path::name>) [--fixed]` | Replays a scoped query across retained Delta ancestry and sibling refs to report which edit introduced, modified, or removed a match/declaration (labeling missing GC'd history as `"unknown"`). |
| `undo` / `redo` | `vepo undo [write_target]` / `vepo redo [write_target]` | Lossless ref-log navigation. |
| `rewind` | `vepo rewind [write_target] <delta_id>` | Repoints ref to an earlier immutable `delta_id`. |
| `assumptions` | `vepo assumptions <list [read_target] \| drop <assumption_id> \| ack <assumption_id> [--for <delta_id>]>` | Manages recorded assumptions; `ack` suppresses repeat warnings for `(assumption_id, candidate_delta_id)`. |
| `logs` | `vepo logs <log_id> [--offset <bytes>] [--limit <bytes>] [--stream <stdout\|stderr\|combined>]` | Retrieves full bounded logs emitted by `run`, `verify`, `compare`, or `queue`. |

---

### 3.5 Execution & Verification Commands

All execution commands include `execution` observability metadata (`worker_tier`, `previous_delta_id`, `changed_paths_count`, `reuse_reason`, `deps_synced`, `total_ms`, `phases_ms`).

#### `vepo run [-t <target>] [--readonly <path>...] [--allow-readonly-warn] [--no-capture] [--timeout <sec>] -- <cmd...>`
Executes `<cmd...>` in an exclusive Private Session Workspace.
- With capture (default): `<target>` is a `WriteTarget`; source edits are 3-way reconciled into `<target>`.
- With `--no-capture`: `<target>` is a `ReadTarget`.
- `--readonly <path>`: Enforced via OS sandbox; if unavailable in a nested sandbox, exits `125` (`SANDBOX_UNAVAILABLE`) unless `--allow-readonly-warn` is passed.
- Background child processes spawned by `<cmd...>` that remain alive prevent the workspace from returning to `idle_clean` (workspace stays `active` until process group exits or is stopped).

#### `vepo verify [read_target...] [--mode <standard|counterfactual>] [--policy <name>] [--test-paths <glob>...] [--test-ops <op_id>...] [--test-ids <id>...] [--ablate <op_id|decl_key>...] [--ablate-all] [--allow-opaque-exit-code] [--reruns <n>] [--timeout <sec>] -- [cmd...]`
Evaluates a pinned immutable candidate and records a `Verdict`. **Never mutates author refs.**
- Either `--policy <name>` or `-- <cmd...>` is REQUIRED (exit `2` `POLICY_REQUIRED` if neither).
- **`--mode standard`:** Privately composes targets (exit `3` on conflict), executes command, records `Verdict` (`passed` | `failed` | `inconclusive`), returns `advisories`.
- **`--mode counterfactual`:**
  - **Regression test identification:** Identifies the regression test set `T_reg` via `--test-ids` / `--test-paths` / `--test-ops`, or automatically from test declarations added/modified in `test_ops` (reported in `CounterfactualMatrix.split`). If no regression tests can be identified or split cleanly, returns `inconclusive` (`split_ambiguous` / `no_test_ops`).
  - **Checks (pinned identical test contents, runner config, and comparable `deps_fingerprint`/`env_fingerprint` across all checks):**
    1. `base_plus_test`: `base_oid + test_ops` MUST compile/load cleanly (`setup_or_compile_error: false`), execute `T_reg`, and fail by assertion on a non-empty subset `F_reg ⊆ T_reg`. *(Unrelated pre-existing test failures outside `T_reg` MUST NOT satisfy bug reproduction.)*
    2. `fix_plus_test`: `candidate` MUST execute every `t ∈ F_reg` and pass all of them without introducing new failures absent on `base_oid`.
    3. `ablation` *(only when `--ablate` is provided, or `--ablate-all` with ≥2 distinct `impl_ops`)*: removing the op MUST cause ≥1 `t ∈ F_reg` to fail by assertion.
  - **Opaque exit-code rule:** Without a structured parser (`structured_test_ids`), `vepo` CANNOT prove that the exact same `t ∈ F_reg` failed on base and passed on fix; it MUST return `inconclusive` (`opaque_exit_code`). Passing `--allow-opaque-exit-code` records `evidence_level: "exit_code_only"` with `uncertainty_reasons: ["opaque_exit_code_cannot_prove_same_test_id"]` and NEVER satisfies a policy requiring `min_evidence = "structured_test_ids"`.
  - **New-API limit:** If a Delta adds a brand-new symbol imported by its test, `base_plus_test` fails compilation/import (`setup_or_compile_error: true`) → `inconclusive`. Use `--mode standard` for new-API features.

#### `vepo compare <read_target1> <read_target2> [read_targetN...] [--cross-test] [--test-from <read_target>] [--policy <name>] [--timeout <sec>] -- [cmd...]`
Evaluates competing candidates on private workers and returns `CompareResult`.
- Default: runs the command against each candidate independently.
- `--cross-test`: extracts each candidate's `test_ops` (plus `--test-from <read_target>` if a third Delta supplies the regression test) and runs every test set against `base`, every individual candidate, and their composition.
- **Aggregate exit code:** `0` if at least one candidate passes all evaluated test sets cleanly; `6` (`VERIFY_FAILED`) if all candidates fail; `5` (`INCONCLUSIVE`) if all checks are inconclusive.

---

### 3.6 Composition, Conflict Lifecycle, Queue & Publication

#### `vepo compose <read_target1> <read_target2> [read_targetN...] [--as <ref>] [--preview]`
Semantically composes 2+ Deltas into an immutable candidate `delta_id` (even when conflicted — **conflict-as-data**).
- `--preview` (or omitting `--as`): creates the immutable candidate `delta_id` without creating or moving any ref.
- `--as <ref>`: creates/updates `<ref>` pointing to the candidate `delta_id` **even if conflicts exist**, enabling `vepo resolve` on `<ref>`.
- Replays recorded `Assumption`s from all inputs against the candidate and returns `conflicts[]` + `advisories`. Exits `3` (`CONFLICT`) if `conflicts.len() > 0`.

#### `vepo conflicts [read_target]` & `vepo resolve [write_target] <path> (--ours | --theirs | --file <path> | --stdin) [--symbol <key>]`
- **Multi-parent conflicts:** Each `Conflict` lists `contributors: [{ delta_id, ref?, snippet }]` for all participating inputs (2 or more).
- **Resolution granularity:** `--ours` / `--theirs` resolves all conflicts in `<path>` unless `--symbol <key>` narrows it to a single declaration/hunk.
- **Durability & restrictions:** Every `vepo resolve` advances `[write_target]` atomically, so partial resolution survives interruption. While `remaining_conflicts > 0`, `vepo land`, `vepo export`, and `vepo verify` MUST refuse with exit `2` (`UNRESOLVED_CONFLICTS`).

#### `vepo restack [write_target | --all] [--onto <git-rev>]`
Re-anchors open refs onto `<git-rev>` (default: host `HEAD`) without touching disk. Returns `{ schema_version, onto_oid, results[] }` with per-ref `status`, `conflicts[]`, and `advisories`.

#### `vepo queue [--land] [--strict] [--policy <name>] [--message <msg>] [--expected-head <git-oid>] [--expected-branch <branch>] <read_target1> <read_target2> ... -- [cmd...]`
Verifies a batch of Deltas using pinned IDs. Requires `--policy <name>` or `-- <cmd...>` (exit `2` `POLICY_REQUIRED` otherwise).
- **Acceptance algorithm:**
  1. Test the full composed batch first. If it passes, accept all (exit `0`).
  2. If the full batch fails, test each candidate solo (in parallel). Candidates that fail solo are rejected (`solo_failed`) *unless* `--allow-dependent` is set (which keeps solo-failing candidates eligible during greedy accumulation).
  3. Starting from the empty set, greedily add remaining candidates in **left-to-right input order**, verifying each incremental composition; any candidate whose addition causes conflict or test failure is rejected (`conflict` or `incompatible_with:<candidate_delta_id>`).
  4. The **exact final accepted candidate** MUST have a passing `Verdict` before publication.
- **Outcome table:**

| Outcome | Exit Code | `--land` Publication |
|---|---:|---|
| Entire batch passes | `0` (`OK`) | Allowed |
| Verified subset, best effort | `8` (`PARTIAL`) | Allowed (lands verified subset) |
| Verified subset, `--strict` | `8` (`PARTIAL`) | **Refused** |
| Nothing passes | `6` (`VERIFY_FAILED`) | **Refused** |
| Verification inconclusive | `5` (`INCONCLUSIVE`) | **Refused** |
| Unresolved composition conflict (all candidates) | `3` (`CONFLICT`) | **Refused** |
| Publication target (`HEAD` or branch) moved | `4` (`STALE`) | **Refused** |

#### `vepo land [write_target] [--message <msg>] [--require-verified] [--policy <name> | --verify-cmd <cmd> | --verdict <verdict_id>] [--expected-head <git-oid>] [--expected-branch <branch>] [--no-verify]`
Publishes `[write_target]` as a commit on the **host repository's current branch (`HEAD`)**. Identical publication guarantees apply to `vepo queue --land`.
- **Triple-pinned CAS:** Pins `(repo_identity, symbolic_branch_ref, head_oid)` before committing. If **either** the symbolic branch (e.g., another terminal switched `main` → `other` at the same OID) **or** `head_oid` changed, MUST abort with exit `4` (`BRANCH_MOVED` / `HEAD_MOVED`).
- **Host checkout safety:** Refuses with exit `7` (`DIRTY_WORKSPACE`) if host checkout has dirty tracked files OR untracked/ignored files that collide with paths added/modified by the commit.
- **Two-phase commit & recovery:** Updates the Git branch ref via CAS first, then synchronizes the clean host index and working tree. If ref update succeeds but checkout synchronization fails (e.g., I/O error/crash), returns exit `1` (`SYNC_INCOMPLETE`) reporting the exact committed OID and recovery command (`git reset --hard HEAD` or `vepo doctor`).
- **Moved `HEAD` (`ref.base_oid != HEAD`):** Auto-composes `[write_target]` onto current `HEAD` (exit `3` on conflict). Under `--require-verified`, if auto-composition yields a different `commit_tree_oid`, landing is rejected (`VERIFY_FAILED`) until re-verified.
- **`--require-verified`:** Enforces all reuse rules in §2.2. A counterfactual verdict satisfies `--require-verified` ONLY when the selected policy explicitly sets `mode = "counterfactual"` and all counterfactual + `min_evidence` requirements were met.

#### `vepo export [read_target] --branch <git-branch> [--force]`
Exports `[read_target]` to a standard Git branch without touching host `HEAD`. `--force` MUST refuse (exit `7` `LOCK_BUSY`) if `<git-branch>` is currently checked out in the host repository or any linked Git worktree.

---

### 3.7 Setup, Observability & GC

| Command | Description |
|---|---|
| `vepo setup <claude\|codex\|cursor\|windsurf\|zed\|vscode\|opencode\|rg\|merge-driver> [--global]` | Installs hooks, shims, and/or MCP config. |
| `vepo doctor` | Checks repo opt-in, hooks, shims, workspace states (`crashed_dirty`, `quarantined_dirty`), incomplete `land` syncs, lock health, and Git limits. |
| `vepo stats [--repo <path>] [--since <dur>]` | Reports cold/warm/live distributions, mount/phase breakdowns, end-to-end overhead, short-command overhead, worker reuse rejection reasons, and lifting coverage. |
| `vepo gc [--dry-run]` | Reclaims unreferenced Deltas and `idle_clean` workspaces only. `--dry-run` reports reclaimable bytes, retained bytes, and retention reason per resource class with explicit logical/physical/shared/unknown disk accounting. See §9 #6 for mandatory GC roots. |

---

## 4. Zero-Instruction Agent Interface (Transparent Layer)

An off-the-shelf coding agent using only ordinary filesystem operations, `rg`, `git`, and test commands receives isolation, durability, and advisories without custom prompts or MCP.

### 4.1 End-to-End Agent Behavior Guarantees

| Ordinary Agent Behavior | Normative Guarantee |
|---|---|
| Starts from a nested directory | Walks ancestors to discover `.vepo-slot-meta` and owning repo root. |
| Writes files, then searches | Read-after-write consistency: native disk, `rg` shim, and workspace-bound CLI/MCP queries reflect the written content (`observed_view: "workspace_disk"` or explicit dirty overlay). |
| Runs `git add` and `git commit` | Staged-only index content and private commits on detached `HEAD` are preserved across capture/recovery and NEVER silently dropped by a disk-only checkpoint; never mutates host `HEAD`. |
| Creates/switches Git branches inside workspace | Isolated to the workspace's private ref namespace; never mutates shared host branches. |
| Starts a background server/watcher | Workspace remains `active` while any child process in its process group is alive; NEVER returned to `idle_clean` or reused. |
| Crashes or exits mid-capture | Lock PID death transitions workspace to `crashed_dirty`; next access or `vepo doctor` reconciles or quarantines without data loss. |
| Searches with `rg` or native search tool | `rg` shim overlays dirty files and falls back transparently to native `rg` for unsupported flags or out-of-workspace paths; plain POSIX tools remain natively consistent on disk. |
| Finishes alongside sibling agents | Checkpoint/stop hooks emit bounded, deduplicated overlap and stale-assumption advisories referencing `refs/vepo/<ref>`. |

### 4.2 Harness Capability & Hook Policy Matrix

| Harness Event | Supported Harnesses | Mode | Latency Budget | Output Channel |
|---|---|---|---|---|
| **Session / Worktree Create** | Claude Code (`WorktreeCreate`), Codex (CLI shim) | Fail-open to native worktree if `vepo` unavailable | Reported in `vepo stats` | Directory path |
| **Transparent `rg` Shim** | All (`vepo setup rg`) | Fail-open to native `rg` on unsupported flags, `RIPGREP_CONFIG_PATH`, out-of-workspace paths (`../`, `/abs`), or non-atomic dirty overlay | <5 ms overlay check | Native `rg` stdout/stderr |
| **Tool Hook (`PostToolUse` Grep)** | Claude Code, Cursor | Fail-open; async recording | <20 ms | Silent |
| **Checkpoint / Pre-Commit / Stop** | Claude Code (`Stop` / `PreToolUse` on `git commit`), Codex (shim exit), Git `pre-commit` | Fail-open on advisories; **fail-closed** on capture failure (`quarantined_dirty`) | `hook_timeout_ms` (default 5 s) | Bounded (`max_advisory_bytes`, default 2 KiB), deduplicated per `(advisory_id, delta_id)` |
| **Session / Worktree Remove** | Claude Code (`WorktreeRemove`), Codex (shim exit) | **Fail-closed** on capture failure (`quarantined_dirty`) | Bounded capture | Silent on success; recovery path on error |

### 4.3 Unified Assumption Recording & Replay Contract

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

### 5.1 Concurrency, Output, `isError` & Schema Parity
1. **Non-blocking dispatch:** `vepo_run`, `vepo_verify`, `vepo_compare`, and `vepo_queue` MUST NOT block read/status/log tools on the same MCP connection.
2. **Per-Ref write serialization:** Concurrent writes to the same `ref` are serialized and CAS-guarded; distinct refs run concurrently.
3. **Unified log retrieval:** Both sync and async execution tools cap inline output (default 16 KiB) and return `log_id`, retrievable via `vepo_logs`.
4. **JSON schema parity:** Machine-readable JSON Schemas (`schemas/v1/*.schema.json`) are normative; CLI `--json` and MCP return identical shapes (`schema_version: 1`).
5. **`isError` mapping:** `ErrorEnvelope` failures return MCP `isError: true`. Structured domain outcomes (`CONFLICT`, `VERIFY_FAILED`, `INCONCLUSIVE`, `PARTIAL`) return `isError: false` with the domain JSON object.
6. **Target inheritance:** All MCP tools (except `vepo_drop`) accept `delta?` (or `deltas?` on `vepo_verify`) as optional, resolving via `.vepo-slot-meta` then server spawn `VEPO_DELTA`.
7. **Lazy read-only startup:** Global `vepo mcp` MUST NOT create `.vepo/` in non-opted-in repos.

### 5.2 MCP Tool Catalog

| Category | Tool | Key Params | Target Kind | Returns |
|---|---|---|---|---|
| **Discovery** | `vepo_delta_create` | `name`, `base?`, `from?`, `reuse?` | — | `{ schema_version, ref, delta_id, base_oid }` |
| | `vepo_delta_list` | `base_oid?` | — | `{ schema_version, deltas: DeltaListItem[] }` |
| | `vepo_status` | `delta?` | `ReadTarget` | `StatusResult` |
| | `vepo_diff` | `delta?`, `against?`, `ops_only?`, `integration?` | `ReadTarget` | `{ schema_version, delta_id, base_oid, observed_view, ops, patch, integration_review?, advisories }` |
| | `vepo_log` | `delta?`, `limit?`, `all_dangling?` | `ReadTarget` | `{ schema_version, entries[] }` |
| | `vepo_history_query` | `delta?`, `grep?`, `symbol?`, `fixed?` | `ReadTarget` | `{ schema_version, timeline[] }` |
| **Read/Search** | `vepo_read` | `delta?`, `path`, `start_line?`, `end_line?`, `symbol?`, `watch?` | `ReadTarget` | `{ schema_version, delta_id, observed_view, path, content, digest, mode, binary, truncated, assumption_id? }` |
| | `vepo_grep` | `delta?`, `pattern`, `paths[]?`, `fixed?`, `ignore_case?`, `word_regexp?`, `context_lines?`, `limit?`, `watch?` | `ReadTarget` | `GrepResult` |
| | `vepo_find_files` | `delta?`, `globs[]?`, `limit?` | `ReadTarget` | `{ schema_version, delta_id, observed_view, paths, complete }` |
| | `vepo_find_symbol` | `delta?`, `name`, `paths[]?` | `ReadTarget` | `{ schema_version, delta_id, observed_view, matches, complete }` |
| | `vepo_symbols` | `delta?`, `path` | `ReadTarget` | `{ schema_version, delta_id, observed_view, symbols }` |
| | `vepo_context` | `delta?`, `path`, `symbol`, `watch?` | `ReadTarget` | `{ schema_version, delta_id, observed_view, symbol, body, digest, assumption_id? }` |
| **Edit** | `vepo_edit` | `delta?`, `path`, `replace?`, `with?`, `all?`, `create?`, `content?`, `patch?`, `expected_digest?`, `expected_delta_id?` | `WriteTarget` | `{ schema_version, ref, delta_id, digest, op_summary }` |
| | `vepo_batch_edit` | `delta?`, `edits[]`, `expected_delta_id?` | `WriteTarget` | `BatchEditResult` |
| | `vepo_rm` / `vepo_mv` | `delta?`, `path` / (`src`, `dst`), `expected_delta_id?` | `WriteTarget` | `{ schema_version, ref, delta_id }` |
| | `vepo_undo` / `vepo_redo` | `delta?` | `WriteTarget` | `{ schema_version, ref, previous_delta_id, delta_id }` |
| | `vepo_rewind` | `delta?`, `to_delta_id` | `WriteTarget` | `{ schema_version, ref, previous_delta_id, delta_id }` |
| | `vepo_drop` | `delta` *(required)*, `force?` | `WriteTarget` | `{ schema_version, dropped_ref, last_delta_id }` |
| **Combine** | `vepo_compose` | `deltas[]`, `as_ref?`, `preview?` | `ReadTarget[]` | `{ schema_version, candidate_delta_id, clean, conflicts[], advisories }` |
| | `vepo_conflicts` | `delta?` | `ReadTarget` | `{ schema_version, delta_id, conflicts[] }` |
| | `vepo_resolve` | `delta?`, `path`, `strategy` (`ConflictStrategy`), `symbol?`, `content?` | `WriteTarget` | `{ schema_version, ref, delta_id, remaining_conflicts }` |
| | `vepo_restack` | `delta?`, `all?`, `onto?` | `WriteTarget` | `{ schema_version, onto_oid, results[] }` |
| **Verify/Run** | `vepo_verify` | `deltas[]?`, `mode?`, `policy?`, `command[]?`, `test_paths[]?`, `test_ops[]?`, `test_ids[]?`, `ablate[]?`, `ablate_all?`, `allow_opaque_exit_code?`, `reruns?`, `timeout_sec?`, `async?` | `ReadTarget[]` | `Verdict` \| `CounterfactualMatrix` \| `JobHandle` |
| | `vepo_compare` | `deltas[]`, `cross_test?`, `test_from?`, `policy?`, `command[]?`, `timeout_sec?`, `async?` | `ReadTarget[]` | `CompareResult` \| `JobHandle` |
| | `vepo_run` | `delta?`, `command[]`, `readonly[]?`, `allow_readonly_warn?`, `capture?`, `timeout_sec?`, `async?` | `WriteTarget` (if `capture`) / `ReadTarget` | `RunResult` \| `JobHandle` |
| | `vepo_queue` | `deltas[]`, `policy?`, `command[]?`, `land?`, `strict?`, `allow_dependent?`, `message?`, `expected_head?`, `expected_branch?`, `async?` | `ReadTarget[]` | `QueueResult` \| `JobHandle` |
| **Jobs/Logs** | `vepo_logs` | `log_id`, `offset?`, `limit?`, `stream?` | — | `{ schema_version, log_id, chunk, next_offset, eof }` |
| | `vepo_job_status` | `job_id`, `wait_ms?` | — | `JobHandle` |
| | `vepo_job_cancel` | `job_id` | — | `{ schema_version, job_id, cancelled }` |
| **Assumptions** | `vepo_assumptions` | `action` (`list`\|`drop`\|`ack`), `delta?`, `assumption_id?`, `candidate_delta_id?` | `ReadTarget` | `{ schema_version, assumptions[] }` |
| **Git** | `vepo_land` | `delta?`, `message?`, `require_verified?`, `policy?`, `verify_cmd?`, `verdict_id?`, `expected_head?`, `expected_branch?`, `no_verify?` | `WriteTarget` | `{ schema_version, commit_oid, tree_oid, branch, advisories }` |
| | `vepo_export` | `delta?`, `branch`, `force?` | `ReadTarget` | `{ schema_version, delta_id, branch, commit_oid, advisories }` |

---

## 6. Core Schemas & Enums

### 6.1 Enumerations

- **`WorkspaceClass`**: `"user_primary"` | `"private_session"`
- **`WorkspaceState`**: `"active"` | `"idle_clean"` | `"crashed_dirty"` | `"quarantined_dirty"`
- **`WorkerTier`**: `"live"` | `"warm"` | `"cold"`
- **`ObservedView`**: `"workspace_disk"` | `"bound_delta"` | `"latest_ref"`
- **`VerificationStatus`**: `"verified"` | `"counterfactual_verified"` | `"untested"` | `"stale"` | `"inconclusive"` | `"failed"`
- **`JobState`**: `"queued"` | `"running"` | `"succeeded"` | `"failed"` | `"cancelled"`
- **`ConflictStrategy`**: `"ours"` | `"theirs"` | `"custom"`
- **`EvidenceLevel`**: `"structured_test_ids"` | `"structured_counts"` | `"exit_code_only"`
- **`AssumptionKind`**: `"grep"` | `"context"` | `"read"`
- **`AssumptionProvenance`**: `"mcp_grep"` | `"mcp_context"` | `"mcp_read"` | `"cli_grep"` | `"cli_context"` | `"cli_read"` | `"rg_shim"` | `"harness_hook"`
- **`Completeness`**: `"complete"` | `"incomplete"`
- **`ReplayOutcome`**: `"unchanged"` | `"changed"` | `"incomplete"` | `"unavailable"` | `"invalidated_by_self"`
- **`StandardVerdict`**: `"passed"` | `"failed"` | `"inconclusive"`
- **`CounterfactualVerdict`**: `"reproduced_and_fixed"` | `"not_reproduced"` | `"still_failing"` | `"ablation_passed"` | `"inconclusive"`
- **`InconclusiveReason`**: `"split_ambiguous"` | `"no_test_ops"` | `"no_impl_ops"` | `"setup_or_compile_error"` | `"zero_tests_executed"` | `"opaque_exit_code"` | `"flaky_rerun"`

### 6.2 Domain Schemas

```json
// GrepResult
{
  "schema_version": 1,
  "delta_id": "d_4b2c...",
  "observed_view": "bound_delta",
  "matches": [{ "path": "src/auth.ts", "line": 42, "column": 10, "text": "verifyToken(tok)", "context_before": [], "context_after": [] }],
  "complete": true,
  "incomplete_reason": null,
  "assumption_id": null
}

// BatchEditInput -> BatchEditResult
// Input: { "edits": [{ "path": "src/a.ts", "replace": "x", "with": "y", "all": false, "expected_digest": "..." }] }
{
  "schema_version": 1,
  "ref": "fix-auth",
  "delta_id": "d_5c1a...",
  "results": [{ "path": "src/a.ts", "digest": "blake3:...", "op_summary": "decl:foo#body" }]
}

// DeltaListItem
{
  "ref": "fix-auth",
  "delta_id": "d_4b2c...",
  "base_oid": "9e0fdef...",
  "parents": ["d_1001..."],
  "verification_status": "verified",
  "updated_at": "2026-12-15T06:00:00Z"
}

// Advisories (Overlap + StaleAssumption)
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

// WorkspaceInfo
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

// ExecutionMeta (embedded in SwitchResult, RunResult, Verdict, CounterfactualMatrix)
{
  "worker_tier": "live",
  "previous_delta_id": "d_3a10...",
  "changed_paths_count": 2,
  "reuse_reason": "same_deps_and_base",
  "deps_synced": false,
  "total_ms": 134,
  "phases_ms": { "acquire": 2, "project": 15, "deps": 0, "exec": 110, "capture": 3, "cleanup": 4 }
}

// JobHandle (retained for idle_ttl_sec after completion; result matches sync tool schema)
{
  "schema_version": 1,
  "job_id": "job_7f21",
  "log_id": "log_7f21",
  "state": "running",
  "elapsed_ms": 1240,
  "result_kind": "Verdict",
  "result": null
}

// Conflict (supports 2+ contributors)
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

// QueueResult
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

### 6.3 `CounterfactualMatrix` & Verdict → Exit Code Mapping

`CounterfactualMatrix` includes: `schema_version`, `verdict_id`, `mode: "counterfactual"`, `pinned_base_oid`, `pinned_delta_ids[]`, `candidate_delta_id`, `pinned_tree_oid`, `policy`, `policy_digest`, `command[]`, `deps_fingerprint`, `env_fingerprint`, `runner_mutated_inputs`, `evidence_level`, `runner_parser`, `split: { method, test_ops[], impl_ops[], regression_test_ids[] }`, `verdict`, `uncertainty_reasons[]`, `checks[]` (each with `role`, `candidate_delta_id`, `outcome`, `exit_code`, `tests_executed`, `failed_test_ids[]`, `passed_test_ids[]`, `skipped_test_ids[]`, `setup_or_compile_error`, `execution`, `log_id`), `inconclusive_reason`, and `advisories`.

| Mode | `verdict` | CLI Exit Code |
|---|---|---:|
| `standard` | `passed` | `0` |
| `standard` | `failed` | `6` |
| `standard` | `inconclusive` | `5` |
| `counterfactual` | `reproduced_and_fixed` | `0` |
| `counterfactual` | `not_reproduced` \| `still_failing` \| `ablation_passed` | `6` |
| `counterfactual` | `inconclusive` | `5` |

### 6.4 `ErrorEnvelope`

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

| Area | Contract |
|---|---|
| **Commit identity & hooks** | `vepo land` and `vepo export` create standard Git commits using repository/global Git `user.name`/`user.email` and run `pre-commit`/`commit-msg` hooks (overridable via `--no-verify`). |
| **File round-trip** | Deltas preserve UTF-8 text, arbitrary binary blobs, POSIX executable bits (`0644`/`0755`), symlinks (target bytes), and valid Git paths byte-for-byte. |
| **Unsupported in v1.0** | SHA-256 Git object formats are unsupported (`vepo init` exits `2` with a clear message). Git LFS pointers, submodules, `.gitattributes` smudge/clean filters, and GPG/SSH commit signing are not lifted semantically (handled as opaque blobs / pass-through; `vepo doctor` warns when present). |
| **Ref mirrors** | Active refs are mirrored read-only to `refs/vepo/<ref>` and deleted on `vepo drop`. |

---

## 8. Compatibility & Breaking Changes vs. Pre-1.0 Surface

| Existing Command / Surface | Status in v1.0 |
|---|---|
| `grep`, `edit`, `run`, `read`, `symbols`, `mv`, `rm` | **Breaking grammar change:** Target moves from optional leading positional arg (`vepo grep fix-auth verifyToken`) to `-t/--target` (`vepo grep -t fix-auth verifyToken`) or scoped implicit context, eliminating `/` ref-vs-path ambiguity. |
| `queue` exit codes | **Breaking change:** Partial best-effort and strict partial refusal exit `8` (`PARTIAL`), and empty accepted set exits `6` (`VERIFY_FAILED`) — replacing pre-1.0 `3` and `1`. |
| `new`, `diff`, `log`, `undo`, `rewind`, `verify`, `compose`, `resolve`, `land`, `export`, `status`, `setup`, `doctor`, `gc`, `stats`, `mcp` | **Retained** (with refinements in §3–§5). |
| `fork` / `rebase` / `ls` | **Aliases** for `new --from` / `restack` / `status`. |
| `open`, `try` | **Distinct convenience wrappers** (editor launch and temporary preview) — retained separately; NOT simple aliases for `switch`. |
| `slot`, `lease`, `mount`, `split`, `apply`, `op`, `merge-driver` | **Advanced / internal plumbing** (hidden under `vepo help-all`). |

---

## 9. Hard Invariants (Normative Contract)

1. **Durability, 3-way reconciliation & complete workspace state:**
   - At most **one** active workspace may bind a given `ref` at a time (`LOCK_BUSY` on second bind).
   - `idle_clean` requires zero uncaptured working-tree edits, zero staged-only Git index differences, zero uncaptured private commits ahead of `base_oid`, and zero live background child processes.
   - Capturing a workspace whose bound `ref` advanced concurrently MUST perform a **3-way semantic compose** `(bound_delta_id, current_ref_delta_id, disk_delta)` so disjoint edits both survive.
   - If capture conflicts or fails, or if staged-only index / private commit state would be lost, the workspace MUST transition to `quarantined_dirty` (or refuse with `DIRTY_WORKSPACE`), return a non-zero error, and remain intact on disk until `vepo workspace recover` or `purge-quarantined`.
   - An `active` workspace whose `owner_pid` is dead MUST be reclassified as `crashed_dirty` on next access or `vepo doctor`, reconciled cleanly or quarantined.
2. **Exhaustive search completeness & workspace consistency:**
   - For every supported query, `complete: true` MUST mean that the returned match set equals an exhaustive evaluation over the declared target, scope, and search semantics (covering regexes, large files, and unindexed blobs).
   - An incomplete search MUST NEVER produce authoritative absence evidence (`Assumption` recording prohibited; plain CLI warns on `stderr` when 0 matches).
   - Transparent `rg` inside a workspace MUST reflect uncheckpointed dirty edits on disk and match native `rg` semantics, falling back to native `rg` whenever exact equivalence is not guaranteed or target paths lie outside the workspace.
3. **Execution isolation:**
   - Pooled Private Session Workspaces MUST NOT leak untracked source files, staged index entries, private commits, or mutated dependency state across Deltas.
   - Transitioning files MUST give changed files a monotonically newer `mtime` and preserve `mtime` on unchanged files.
   - Incompatible `deps_fingerprint` / `env_fingerprint` MUST synchronize or route to a compatible worker—never silently run against mismatched packages.
4. **Publication & verdict integrity:**
   - `vepo land` and `vepo queue --land` MUST pin `(repo_identity, symbolic_branch_ref, head_oid)` via CAS, refuse dirty host checkouts or untracked/ignored path collisions (`DIRTY_WORKSPACE`), and report `SYNC_INCOMPLETE` if checkout sync fails after ref update.
   - `--require-verified` MUST enforce all reuse eligibility rules in §2.2 (`policy_digest`, `pinned_tree_oid`, fingerprints, `runner_mutated_inputs == false`, `min_evidence`), even when `--verdict` is explicit.
   - `vepo queue` MUST require `--policy` or `-- <cmd...>` and MUST verify the exact final candidate before landing.
5. **Zero lock-in:** Any Delta is exportable to a standard Git branch via `vepo export --branch` (refusing `--force` on any branch checked out in host or linked worktree), and host `HEAD` is never modified except by explicit `vepo land` or `vepo queue --land`.
6. **Complete GC roots & concurrent pinning:**
   - `vepo gc` and automatic size-cap eviction MUST ONLY touch `idle_clean` workspaces and MUST retain all Deltas, ancestors, and blobs reachable from: (a) active, `crashed_dirty`, and `quarantined_dirty` workspaces, (b) in-flight `run`/`verify`/`compare`/`compose`/`queue` pinned IDs through completion, (c) retained `Verdict`s and their candidates, (d) unresolved conflicts and retained undo/redo ref-logs, and (e) inspectable `Assumption`s.
