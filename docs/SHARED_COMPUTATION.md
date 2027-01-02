# Vepo Shared Computation Architecture

## Select source files for trusted native commands

By default, native compute gives each step the full source tree. Use `--selected-inputs` when each step declares all the source files it needs and you want to avoid copying unrelated files.

```sh
vepo compute run left --plan plan.json --selected-inputs
vepo compute batch left right --plan plan.json --selected-inputs --jobs 2 --json
```

Each Delta must have a pinned Git base. Use `PathPrefixes`, `Globs` or `FullTree` for every step. Vepo rejects `Observed` and the combination of `--selected-inputs` with `--virtual`. Selected runs and batches share a separate action cache namespace, even for `FullTree`.

On a cache miss, Vepo materializes only the source paths in the step’s input Merkle tree, preserving executable bits and symbolic links. Select a link’s target separately if the command needs it. Vepo then overlays read-only upstream artifacts as usual. In the package example below, the `check` step receives `client/expected` and the generated `dist/value`. Its workspace omits `lib/value`.

This option controls workspace contents. Native commands and symlinks can still access host paths subject to the usual platform permissions. Use trusted plans and tools, and disable caching for steps that depend on mutable host state.

## Reuse a step only within one batch

Suppose a plan has a `compile` step and a `test` step that consumes its outputs. To reuse a warm build and run fresh tests once per distinct action key, use `--batch-only test`.

```sh
vepo compute batch left right --plan plan.json --selected-inputs --batch-only test --jobs 2 --json
```

Repeat `--batch-only STEP` to select more steps. Each selected step ignores persistent action cache hits and writes no persistent action record. Declared outputs still go to the content-addressed store for downstream steps. All other steps keep their usual cache behavior.

A later request for a successful result in the same batch reports `BatchHit` and contributes to `cache_hit_count`. Concurrent followers report `InflightCoalesced` and can share a failure. A request made after a failure runs the step again.

Choose only deterministic, cacheable steps. Vepo rejects unknown step names, noncacheable steps, `Observed` inputs and virtual steps that fail the usual cache eligibility checks. Vepo cannot infer whether sharing is safe. For mutable inputs, set `"cacheable": false` and omit the step from `--batch-only`.

To start each batch with fresh results and share repeated work inside it, use `--batch-only-all`. This applies to every cacheable step, including steps added to the plan later. Steps marked `"cacheable": false` still run independently. The same eligibility checks apply. Choose either `--batch-only-all` or one or more `--batch-only STEP` flags.

```sh
vepo compute batch left right --plan plan.json --batch-only-all --jobs 2 --json
```

## Test retained alternatives before promotion

Set `FULL_GROUP_ID` to the full `group` value from the [retained fork receipt](INTERFACE_SPEC.md#retain-alternatives-before-choosing-active-refs). For a group containing `small` and `large`, use a native plan that declares all required inputs and has a deterministic, cacheable `test` step.

```sh
vepo compute batch --variant-group "$FULL_GROUP_ID" small large \
  --plan plan.json --selected-inputs --batch-only test --jobs 2 --json
```

To run every choice, replace `small large` with `--all-choices`. This flag requires `--variant-group` and cannot be combined with positional names. Omitting both the names and `--all-choices` is an error.

With `--variant-group`, every positional argument names a choice in that group. A same-named ref has no effect. To test ordinary refs or Delta IDs, run a separate batch without the flag. Each step report carries the retained child's full `delta_id`. Check step results before choosing a winner, since `--json` can exit successfully even when a step fails.

The batch creates no refs and promotes no choices. Once the batch has pinned the parent, dropping the group leaves that run intact. Keep the group until you have promoted any choices you want to retain. Later promotion requires the group to still exist.

## Inspect CLI batch totals

Each completed `vepo compute batch` records one `ComputeBatch` event, including when steps fail. Streaming with `--jsonl` still produces one telemetry event for the whole batch.

```sh
vepo stats --repo-only --since 24h --json
```

Look for the optional `compute_batch` object. It sums `batches`, `candidates` and `failed_steps` across matching events. The nested `steps` object counts each outcome separately through `executed`, `cache_hit`, `batch_hit`, `inflight_coalesced`, `early_cutoff` and `skipped_failed_dep`. Background integration has its own `integration` totals.

`wall_ms` sums batch durations and `child_cpu_ms` sums child CPU time. Two overlapping one-second batches contribute 2,000 ms of wall time. To estimate time saved, compare elapsed time against a baseline running the same work.

## Reuse an executable path on macOS

Use `vepo compute batch --warm-program STEP` when many jobs launch the same standalone executable with different inputs. Repeat the flag for additional steps. Vepo requires macOS with Seatbelt available and rejects the request before execution on unsupported hosts.

For example, suppose `tools/check` is a tracked executable that takes an input filename. Save this plan outside the source tree.

```json
{
  "steps": [
    {
      "name": "package",
      "inputs": {"PathPrefixes": ["tools/check"]},
      "command": ["/bin/cp", "tools/check", "check"],
      "outputs": ["check"]
    },
    {
      "name": "test",
      "deps": ["package"],
      "inputs": {"PathPrefixes": ["cases/input"]},
      "command": ["./check", "cases/input"]
    }
  ]
}
```

```sh
vepo compute batch left right --plan plan.json --selected-inputs --warm-program test --json
```

Each selected step must have exactly one direct dependency. The first element of its `command` array must be `./NAME`, where `NAME` is a single filename containing only ASCII letters, digits, dots, dashes and underscores. Vepo rejects `.` and `..`. The dependency must declare `NAME` itself as an output root and produce a regular executable file there. A symlink, a file inside a declared directory or a shell wrapper such as `sh -c './check'` does not qualify.

On execution, Vepo launches a verified copy with mode `0555` at a stable absolute path inside the dependency’s artifact directory. The job keeps its working directory and usual artifact overlay. Here, `cases/input` still resolves in the job workspace. Programs that inspect `argv[0]` or locate libraries or data beside their executable can behave differently. Omit the flag if they depend on the workspace executable path.

A stable path can reduce repeated launch costs. Creating and verifying the copy costs time and disk space. The flag leaves action caching enabled for cacheable steps. Add `--batch-only test` for fresh tests once per distinct key in each batch. Use only trusted programs. Verification checks the copy against the artifact and cannot establish that the program is trustworthy or deterministic. Set `"cacheable": false` for steps that depend on mutable state.

## Shared virtual execution on Linux

Use a saved Git-based Delta and a JSON plan. Each action runs from `/work` in its own Bubblewrap namespace with a private FUSE view. The executor requires Linux, access to `/dev/fuse`, `/usr/bin/fusermount3`, `/usr/bin/bwrap` and working user namespaces. An explicit virtual request fails on unsupported hosts. Omitting `--virtual` from compute selects the existing physical executor.

```sh
vepo compute batch left right --plan plan.json --virtual --jobs 2 --json
vepo compute run left --plan plan.json --virtual
vepo run left --virtual --no-capture --plan plan.json
```

### Receive step results during a batch

```sh
vepo compute batch "$LEFT" "$RIGHT" --plan plan.json --virtual --jobs 2 --jsonl
```

Choose either `--jsonl` for incremental delivery or `--json` for one aggregate. Both work with physical and virtual compute. Each flushed line with `type` equal to `step` contains the input `label` and the ordinary step `report`. Match `report.delta_id` against the saved revision you submitted, including when the label is a moving ref. Check `step_name`, `status` and `exit_code`. A skipped dependent has its own report. Each step follows its own Delta’s dependency reports. A downstream step can arrive before an unrelated root step on the same or another Delta. The final report still uses deterministic topological order. Drain stdout promptly since slow readers can stall workers.

When two ready steps in one batch have the same cacheable action key, the second can wait for the first result without occupying a worker. This lets an unrelated action start even if adjacent candidates request the same work. Each request still gets its own step name, label and revision. A shared result has status `InflightCoalesced` and zero additional execution time. The requesting step still waits for the shared action and report delivery. Failed actions can satisfy overlapping requests but do not enter the persistent cache. Later requests can run them again. The worker limit also applies to report delivery, so keep stream consumers responsive.

A final line with `type` equal to `complete` contains `batch`, the same aggregate structure returned by `--json`, including all step output again. Require this line, successful process exit, the expected IDs and steps, and zero failures before accepting the batch. Step failures can still yield exit zero. On a transport or engine error, earlier steps may have completed and populated the action cache. Treat a truncated stream as incomplete.

Here is a minimal plan for a repository with tracked files `lib/value` and `client/expected`. Keep the plan outside the source view. Check each step's exit code in batch JSON, since the CLI can return success for a complete report containing failed actions.

```json
{
  "steps": [
    {
      "name": "package",
      "inputs": {"PathPrefixes": ["lib"]},
      "command": ["/bin/sh", "-ec", "mkdir dist && cat lib/value > dist/value"],
      "outputs": ["dist"]
    },
    {
      "name": "check",
      "inputs": {"PathPrefixes": ["client"]},
      "deps": ["package"],
      "command": ["/usr/bin/cmp", "client/expected", "dist/value"]
    }
  ]
}
```

Each virtual engine opens the FUSE device and runs a Bubblewrap namespace probe before serving cached actions. A cache hit skips the workspace mount, so it cannot detect a later mount failure.

The `run --virtual --no-capture --plan` shortcut applies the same repository configuration and lease checks as a single virtual diagnostic. It checks again for writers and unfinished transitions and verifies the selected revision before reporting. Use `compute run` to target an immutable saved revision independently of active editing.

The example executes fresh. To share a deterministic step, set its `env.VEPO_FROZEN_HOST_ID` to the 64 hexadecimal characters of the trusted runtime image's SHA-256. This is a caller assertion. Vepo hashes declared system tools, the resolved system command, Bubblewrap and mounted configuration, but cannot attest to the host image. Keep the runtime including `/usr` immutable throughout use and change the ID whenever the image changes. Leave the ID unset or use `"cacheable": false` for mutable or unknown inputs, time, randomness, machine-specific behavior or side effects. Network access is disabled during execution. This boundary assumes trusted plans and deterministic tools.

For pnpm, run `vepo prepare-pnpm left --filter client` once in a supported workspace and use the returned digest as `toolchain.installation_id` on each step requiring it. Use the same pinned tools during preparation and execution. The runner controls PATH and pnpm dependency verification. Include all workspace files that the command needs in the source selector. The batch authenticates the package image once per installation and checks installation inputs against each revision before cache lookup. Changing package inputs requires a matching prepared installation.

### What a consumer sees

* The input Merkle tree controls both lookup and directory listing. Unselected source files are absent. Observed selectors use the conservative selected tree without accepting a previous read trace as proof. Source, frozen packages and mounted artifacts are read-only. When using a frozen installation, every path component named `node_modules` is protected, including missing workspace directories. Direct tool caches to `/tmp` or a writable sibling directory. Writes to fresh paths live in the private upper.
* Declare outputs at fresh paths with visible parent directories. Vepo rejects roots that already exist in the selected source, package image or upstream artifacts before starting the producer. Successful jobs stream regular files and directories from the mounted view into the existing atomic CAS stage. Output symlinks, reserved paths, overlapping roots and artifacts over 128 MiB or 16,384 entries are rejected. Modes preserve executable status. Consumers mount the authenticated manifest and read file bodies on demand. Even when a producer reruns, an identical sealed artifact allows downstream reuse.
* The graph shares the existing action store, singleflight and prune guard. At most four virtual actions per compute root can hold lanes across clients. `--jobs` limits workers within a call. Each pinned batch verifies an immutable artifact once on cache hits. File reads from mounted artifacts still authenticate their contents. Physical costs include Git objects, package and tool images, CAS data and staging, SQLite, lock files, mount points, memory for private writes and retained artifact bytes, and sandbox scratch space. Preparing dependencies and building the runner are separate operations.

### Integration feedback

Pass the plan object as `virtual_compute` in `vepo_verify` with `deltas`, or in a `vepo mcp --integrate` session plan with `groups` and `target_ref`. Omit the private `command` field. Use absolute executable paths for integration. Up to 32 virtual combinations can be requested. External session inputs disable action reuse. Ordinary named reads and edits receive feedback bound to their saved revisions. A changed ref, target or verification profile invalidates that selection. A green diagnostic grants no authority to publish.

For native private integration plans, inspect `integration.passing_substitutions` alongside `integration.candidates`. Each entry identifies two rows by `failed_index` and `passed_index`, zero-based offsets into the full `integration.candidates` array of this response only, including pending rows. Use these offsets because distinct author names can share a build ID. The entry links `failed_build_id` to `passed_build_id` and gives the `name` and full `delta_id` of the one changed choice in `from` and `to`. Every other name and saved ID must match in group order. Both checks must have completed on the same target and profile with distinct projected inputs and confirmed no input mutation. Only a successful exit paired with a failure code from 1 through 125 qualifies. Virtual plans report an empty list because their digests include output artifacts and can differ even for identical source inputs. For example, if `[ash, blue]` fails while `[oak, blue]` and `[ash, red]` pass, the report shows both alternatives. Neither observation identifies a unique cause or predicts what will happen on another revision.

The session derives these entries from current rows without scheduling more work. Missing, stale, pending, conflicting and inconclusive results provide no evidence. A report can contain no substitutions or omit the field when the snapshot is unavailable. Inspect the full matrix before choosing an alternative. Exercise this behavior with `python3 -IB examples/integration/oracle.py "$PWD/target/debug/vepo"` on a host supporting private checks.

Cancelling an MCP verification or interrupting a plan diagnostic stops scheduling further work and terminates the active virtual command. Independent callers waiting on the same action can retry after cleanup. Completed successful actions remain reusable.

On a Linux runner with the prerequisites, run the real mount checks using these commands.

```sh
cargo test -p vepo-project --lib virtual_cancellation -- --ignored
cargo test -p vepo-cli --test compute_cli --test code_mode virtual -- --ignored
python3 -IB examples/integration/motion.py "$PWD/target/debug/vepo" --virtual
```

## Overview

Vepo's shared computation architecture generalizes PR #56's single-slot, pnpm/Barry-specific `--sdk-build` cache into reusable, cross-platform, content-addressed computation primitives so the marginal cost of developing and verifying an additional software candidate approaches the cost of its unique work.

### Core Components

1. **Generalized Computation Engine (`crates/vepo-project/src/compute/`)**:
   - **Declarative DAG Plans (`spec.rs`)**: `ComputeSpec` and `ComputePlan` express multi-stage build and verification DAGs (`inputs`, `outputs`, `deps`, `env`, `readonly_paths`, `toolchain`, `cacheable`), validated with Kahn's topological sort, strict glob compilation, and canonical path-prefix checks.
   - **Base-OID-Independent Content Keying & Merkle Subtree Hashing (`key.rs`)**:
     - `recipe_digest` binds command, outputs, the declared environment and default PATH, `readonly_paths`, platform, and binary toolchain hashes under `vepo.compute.recipe.v2` — independent of `base_oid`. The executor clears inherited variables, applies declared overrides and limits Git discovery to the job.
     - `BaseMerkleCache` memoizes canonical directory Merkle tries per `(base_oid, InputSpec)` and folds each candidate Delta's `k` matching touched paths in `O(k * depth + modified_dir_fanout)` via CoW `Arc<MerkleNode>` updates (re-hashing each modified directory's sorted sibling entries along the path to the root), producing digests bit-for-bit identical to full-tree hashing while remaining base-OID-independent (cache hits survive rebases onto unrelated commits).
     - Upstream `artifact_digest` values fold directly into downstream `input_digest`s, enabling **early cutoff**: if an upstream build re-runs (e.g., after a comment-only edit) and emits identical output bytes, downstream consumers skip execution.
   - **Content-Addressed Artifact CAS & SQLite WAL Multi-Variant Action Cache (`store.rs`)**:
     - Immutable output artifacts live at `.vepo/compute/artifacts/<digest>/` with atomic tempdir staging, BLAKE3 manifest verification, symlink-ancestor rejection, and APFS `clonefile(2)` / copy materialization (never hardlinks, preventing CAS mutation).
     - `.vepo/compute/cache.db` (SQLite WAL with `busy_timeout = 5000` set before WAL mode) indexes multiple concurrent build variants simultaneously without thrashing, tracks hits/LRU timestamps, refuses to cache non-zero exits, and supports grace-windowed LRU pruning (`vepo compute prune`).
   - **Two-Level Singleflight Deduplication (`singleflight.rs`)**:
     - 64-shard in-process `Mutex` + `Condvar` (panic-safe `LeaderGuard`) plus per-key cross-process `flock(2)` lockfiles under `.vepo/compute/inflight/<key>.lock`, with a lock-free cache-hit fast path.
   - **Fast CoW Workspace Executor & Batch Scheduler (`executor.rs`, `engine.rs`)**:
     - Materializes each immutable Git base tree once under `.vepo/compute/bases/<base_oid>/`, clones per-job workspaces via APFS `clonefile(2)`, overlays only the Delta's touched paths, projects upstream artifacts into the workspace, runs under macOS Seatbelt (probed once via `OnceLock`, never spoofable by child output), and records exact wall and child CPU (`wait4`) timings.
     - On Linux, the compute executor uses file permissions to protect upstream artifacts. Run jobs as an unprivileged user. These permissions do not guarantee immutability for root or a process that can change them.
     - `ComputeEngine::run_batch` dispatches ready steps in FIFO order and prioritizes delivery of completed shared results across a bounded worker pool with common-subexpression elimination (CSE), singleflight coalescing, and transitive failure skipping.
2. **PR #56 Generalization (`crates/vepo-project/src/vfs_engine/`, `crates/vepo-project/src/pnpm/build.rs`)**:
   - Generalized `Role::Producer` to accept configurable `always_keyed_prefixes` and `ignored_prefixes` (removing hardcoded `"sdk/"` and `"node_modules/"` checks from `vfs_engine.rs`).
   - Generalized `Role::Consumer` to support multiple simultaneous non-overlapping read-only mounted artifacts (`Consumer(Vec<String>)`) protecting all mounted roots and ancestors.
   - Upgraded `pnpm/build.rs` from a single rolling `.vepo/sdk-builds/<installation_id>` file + global lock to a multi-variant CAS (`blobs/`, `records/`, `traces/`) with lock-free cache-hit reads, per-variant inflight locks, and automatic migration from legacy single-slot cache files.
3. **Deduplication in `vepo compare` and `vepo verify` (`crates/vepo-cli/src/verify_engine.rs`)**:
   - `vepo compare` and `vepo verify --mode counterfactual` deduplicate checks by candidate ID, tree content, command and configuration. Each invocation runs its unique commands serially because commands can compete for exclusive resources such as a local port. Compute batches still run in parallel.
   - Implemented and unit-tested `lookup_cached_verdict` (backed by `VepoStore::find_valid_verdict`) as a helper in `verify_engine.rs` with full `vepo.toml` (`setup_cmd`, `readonly_paths`, `sync_files`, `services`) environment binding and strict non-canonical path handling (not yet wired into default `vepo verify` to preserve fresh-run semantics).
4. **CLI Interface (`crates/vepo-cli/src/compute_cmd.rs`)**:
   - Added `vepo compute run`, `vepo compute batch`, `vepo compute stats`, and `vepo compute prune` (human and `--json` output).
   - `vepo compute batch --json` always exits `0` after emitting the structured JSON `BatchReport` (returning per-candidate/per-step exit codes and failure counts so harnesses can inspect all verdicts), whereas human mode exits `1` if any step fails.
5. **macOS Execution Overhead Root-Cause Fix (`crates/vepo-project/src/lib.rs`, `crates/vepo-project/src/mac_skeleton/private.rs`)**:
   - **Root cause of the `Results.md` +39ms/+112ms / 2.37x Python regression** (`Results.md` is an earlier benchmark write-up that is not kept in this repository): Vepo unconditionally injected `PYTHONPYCACHEPREFIX=<fresh empty tempdir>`. In CPython, `PYTHONPYCACHEPREFIX` redirects *all* `.pyc` lookups globally — including stdlib and `site-packages` — even when `PYTHONDONTWRITEBYTECODE=1` is set, forcing CPython to re-parse and compile stdlib `.py` files on every launch.
   - **Fix**: Replace unconditional `PYTHONPYCACHEPREFIX` injection with `PYTHONDONTWRITEBYTECODE=1` (preserving explicit caller `PYTHONPYCACHEPREFIX` or `PYTHONDONTWRITEBYTECODE`, clearing `PYTHONPYCACHEPREFIX` in isolated `Diagnostic` runs, and purging any pre-existing `~/Library/Caches/com.apple.python/<slot>` on macOS warm slots).
   - Private execution on macOS and Linux can write files in parallel from the pinned Git tree. In an empty checkout with at least 32 files and at most 64 MiB of blob data, each worker verifies its Git objects before creating files. Delta edits use the same projection rules as the serial path. Larger and smaller trees retain the macOS APFS clone cache or serial projection. Long-lived macOS leases prefer verified APFS clones to preserve base modification times and avoid repeated Git hashing on sync. A lease seeded from a btrfs snapshot keeps its tree and index.

---

## Reproducible Benchmark Evidence (Git vs Vepo)

Benchmarked on Apple M4 (10 cores, macOS 15.8.3, Python 3.14.7, Git 2.53.0) using the self-contained harness in `scripts/bench-shared-compute.py`:

```sh
python3 scripts/bench-shared-compute.py \
  --vepo ./target/release/vepo \
  --out /tmp/vepo-sc-bench \
  --candidates 1,3,5,10 \
  --jobs 1,2,4,8 \
  --repeats 3
```

### 1. Launch Overhead Diagnostic (Fixing `Results.md`)

On the pre-fix binary, `python3_stdlib_imports` suffered **+1,106 ms (6.12x)** overhead due to `PYTHONPYCACHEPREFIX`. After the fix:

| Probe | Git Worktree (ms) | Vepo `run --no-capture` (ms) | Overhead (ms) | Python Overhead Above `true` |
|---|---:|---:|---:|---:|
| `/usr/bin/true` | 3.95 | 40.50 | +36.55 | — |
| `python3 -S -c pass` | 23.31 | 67.31 | +44.00 | +7.45 ms |
| `python3 -c pass` | 31.72 | 85.63 | +53.92 | **+17.37 ms** (down from +39 ms) |
| `python3` stdlib imports | 58.36 | 100.70 | +42.34 | **+5.79 ms** (down from +1,106 ms) |

### 2. Ten Competing Implementations (K Scaling at J=4, 3 Repeats)

| K | Git Fresh (ms) | Git Warm (ms) | Git Manual Cache (ms) | Vepo Cold (ms) | Vepo Warm Re-verify (ms) | Vepo Marginal K+1 (ms) | Speedup vs Git Warm | CPU Speedup | Correctness |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 1 | 852.3 | 812.0 | 858.7 | 770.8 | 18.3 | 177.3 | **1.05x** | 0.93x | PASS |
| 3 | 874.8 | 854.1 | 878.8 | 853.5 | 21.2 | 169.0 | **1.00x** | 2.05x | PASS |
| 5 | 1825.7 | 1778.9 | 1324.0 | 946.6 | 25.1 | 171.8 | **1.88x** | 2.86x | PASS |
| 10 | 2652.5 | 2544.7 | 1651.8 | 1124.4 | 100.7 | 169.1 | **2.26x** | **3.88x** | PASS |

### 3. Concurrency Scaling (K=10, 40 Logical Tasks)

| Jobs (J) | Git Warm Wall (ms) | Git Manual Cache Wall (ms) | Vepo Cold Wall (ms) | Git Warm CPU (ms) | Vepo Cold CPU (ms) | Redundant Avoided | Wall Speedup | CPU Speedup |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8131.0 | 4286.8 | 2199.9 | 7197.0 | 1845.3 | 27/40 (67.5%) | **3.70x** | **3.90x** |
| 2 | 4090.3 | 2391.3 | 1377.4 | 7342.6 | 1860.9 | 27/40 (67.5%) | **2.97x** | **3.95x** |
| 4 | 2475.4 | 1590.1 | 1076.7 | 7684.5 | 1947.4 | 27/40 (67.5%) | **2.30x** | **3.95x** |
| 8 | 1972.6 | 1364.7 | 957.1 | 9912.6 | 2171.5 | 27/40 (67.5%) | **2.06x** | **4.56x** |

### 4. Divergent Revisions, Multi-Variant Builds & Early Cutoff (J=4)

| System | Wall Median (ms) | CPU Median (ms) | Notes |
|---|---:|---:|---|
| `git-worktree-warm` | 2754.9 | 9315.4 | Full rebuild per candidate |
| `git-worktree-manual-cache` | 2539.2 | 6765.4 | Single clean-`main` cache only |
| `vepo-compute-batch` | **1974.1** | **3481.2** | **1.40x** vs git-warm, **1.29x** vs manual-cache; 6 early cutoffs; rebased candidate hit in **19.9 ms**; **11/11 exact equivalence (55 materialized output files compared by SHA-256, 0 mismatches)** |

### 5. Where Performance Regresses & Storage Overhead

- **Zero-sharing tiny-task regression**: When 10 candidates have **0% shared work** and every task takes only ~5 ms, Vepo's per-job CoW workspace setup, hashing, and cache bookkeeping take **829.8 ms** vs Git Warm's **499.9 ms** (**1.66x slower**). Shared computation wins decisively whenever shared build/check work exceeds ~10–15 ms per job, and regresses on unshared micro-tasks.
- **Storage overhead (APFS physical blocks vs logical bytes)**:
  - `.vepo/compute/` (multi-variant cache): **216.0 KiB physical** (53.4 KiB logical, 72 files)
  - 10 built Git worktrees: **1.68 MiB physical** (221.5 KiB logical, 440 files) — **8.0x less physical disk usage**.

---

## Engineering Retrospective: What Worked, What Failed, What Vepo Still Needs

### What Worked
- **Parallel Vepo-native development**: Six concurrent subagents authored six isolated Vepo Deltas (`sc-overhead`, `sc-engine-a`, `sc-engine-b`, `sc-sdk-generalize`, `sc-cli-verify`, `sc-bench`) with zero working-tree edits and zero checkout collisions. Five hardened Deltas composed algebraically into a single 59-op candidate with **0 conflicts**.
- **Competing architectures + independent adversarial review**: Building Architecture A (SQLite WAL + ephemeral CoW workspaces) and Architecture B (flat-file CAS + `O(k)` Merkle hashing + recycled warm worker slots) against the same API contract, then auditing both with independent adversarial reviewers, surfaced 16 real soundness/isolation bugs before merge and let us synthesize the strongest hybrid (Architecture A's isolation/SQLite WAL + Architecture B's verified-sound `O(k)` `BaseMerkleCache`).
- **Root-causing `Results.md`**: Fixing `PYTHONPYCACHEPREFIX` eliminated over 1,100 ms of stdlib compilation overhead per Python launch.

### What Failed (and Was Rejected/Fixed)
- **Recycled mutable worker slots (Architecture B)**: Adversarial review showed that reusing mutable worker directories across jobs leaks file permissions (`chmod`), empty directories, and `chmod 000` subtrees, and collides across concurrent processes without per-slot locking. Ephemeral APFS CoW clones from an immutable base cache proved both safer and simpler.
- **Hardlink CAS fallback (Architecture A v1)**: Falling back to `fs::hard_link` on non-APFS filesystems allowed child processes or cleanup `chmod` to mutate CAS blobs in place; replaced with `apfs_clonefile` -> `fs::copy`.
- **Child-stderr Seatbelt fallback (Architecture A v1)**: Triggering unsandboxed fallback from child exit code 71 + stderr string was trivially spoofable; replaced with a one-time benign `/usr/bin/true` probe via `OnceLock`.

### What Vepo Still Needs
1. **Cross-platform observed-input tracing**: Inside `compute/`, `InputSpec::Observed` currently hashes all non-ignored files when no trace is passed (Linux FUSE tracing currently lives in `vfs_engine`/`pnpm` and is not yet wired into `compute/`). Wiring Linux FUSE tracing into `compute/` and adding lightweight macOS EndpointSecurity / FSKit / `fs_usage` or `ptrace`/`fanotify` observation will unlock automatic minimal dependency discovery without declarative prefixes.
2. **Persistent daemon / warm runner to cut the ~35 ms CLI launch floor**: Single-command `vepo run --no-capture` still pays ~35 ms for Rust CLI startup, SQLite open, and private checkout setup. A persistent local compute worker daemon (keeping `VepoStore`, `BaseMerkleCache`, and warm CoW slots resident) would bring single-invocation overhead close to ~3–5 ms.
3. **Remote / team-shared CAS & action cache**: The content-addressed `(recipe_digest, input_digest) -> artifact_digest` protocol is ready for HTTP/S3/gRPC remote caching so CI and developer machines share builds seamlessly.
4. **Incremental compiler-state seeding**: Extending artifacts from read-only outputs to copy-on-write seeded incremental state (e.g., `.tsbuildinfo`, `target/`, `.pytest_cache/`) would further shrink unique-work execution times.
