# Vepo Shared Computation Architecture

## Overview

Vepo's shared computation architecture generalizes PR #56's single-slot, pnpm/Barry-specific `--sdk-build` cache into reusable, cross-platform, content-addressed computation primitives so the marginal cost of developing and verifying an additional software candidate approaches the cost of its unique work.

### Core Components

1. **Generalized Computation Engine (`crates/vepo-project/src/compute/`)**:
   - **Declarative DAG Plans (`spec.rs`)**: `ComputeSpec` and `ComputePlan` express multi-stage build and verification DAGs (`inputs`, `outputs`, `deps`, `env`, `readonly_paths`, `toolchain`, `cacheable`), validated with Kahn's topological sort, strict glob compilation, and canonical path-prefix checks.
   - **Base-OID-Independent Content Keying & `O(k)` Merkle Subtree Hashing (`key.rs`)**:
     - `recipe_digest` binds command, outputs, env, `readonly_paths`, platform, and binary toolchain hashes under `vepo.compute.recipe.v1` — independent of `base_oid`.
     - `BaseMerkleCache` memoizes canonical directory Merkle tries per `(base_oid, InputSpec)` and folds each candidate Delta's `k` matching touched paths in `O(k * depth)` via CoW `Arc<MerkleNode>` updates, producing digests bit-for-bit identical to full-tree hashing while remaining base-OID-independent (cache hits survive rebases onto unrelated commits).
     - Upstream `artifact_digest` values fold directly into downstream `input_digest`s, enabling **early cutoff**: if an upstream build re-runs (e.g., after a comment-only edit) and emits identical output bytes, downstream consumers skip execution.
   - **Content-Addressed Artifact CAS & SQLite WAL Multi-Variant Action Cache (`store.rs`)**:
     - Immutable output artifacts live at `.vepo/compute/artifacts/<digest>/` with atomic tempdir staging, BLAKE3 manifest verification, symlink-ancestor rejection, and APFS `clonefile(2)` / copy materialization (never hardlinks, preventing CAS mutation).
     - `.vepo/compute/cache.db` (SQLite WAL with `busy_timeout = 5000` set before WAL mode) indexes multiple concurrent build variants simultaneously without thrashing, tracks hits/LRU timestamps, refuses to cache non-zero exits, and supports grace-windowed LRU pruning (`vepo compute prune`).
   - **Two-Level Singleflight Deduplication (`singleflight.rs`)**:
     - 64-shard in-process `Mutex` + `Condvar` (panic-safe `LeaderGuard`) plus per-key cross-process `flock(2)` lockfiles under `.vepo/compute/inflight/<key>.lock`, with a lock-free cache-hit fast path.
   - **Fast CoW Workspace Executor & Batch Scheduler (`executor.rs`, `engine.rs`)**:
     - Materializes each immutable Git base tree once under `.vepo/compute/bases/<base_oid>/`, clones per-job workspaces via APFS `clonefile(2)`, overlays only the Delta's touched paths, mounts upstream artifacts read-only, runs under macOS Seatbelt (probed once via `OnceLock`, never spoofable by child output), and records exact wall and child CPU (`wait4`) timings.
     - `ComputeEngine::run_batch` schedules topological levels across a bounded worker pool with common-subexpression elimination (CSE), singleflight coalescing, and transitive failure skipping.
2. **PR #56 Generalization (`crates/vepo-project/src/vfs_engine/`, `crates/vepo-project/src/pnpm/build.rs`)**:
   - Generalized `Role::Producer` to accept configurable `always_keyed_prefixes` and `ignored_prefixes` (removing hardcoded `"sdk/"` and `"node_modules/"` checks from `vfs_engine.rs`).
   - Generalized `Role::Consumer` to support multiple simultaneous non-overlapping read-only mounted artifacts (`Consumer(Vec<String>)`) protecting all mounted roots and ancestors.
   - Upgraded `pnpm/build.rs` from a single rolling `.vepo/sdk-builds/<installation_id>` file + global lock to a multi-variant CAS (`blobs/`, `records/`, `traces/`) with lock-free cache-hit reads, per-variant inflight locks, and automatic migration from legacy single-slot cache files.
3. **Parallel `vepo compare` & Sound `vepo verify` Caching (`crates/vepo-cli/src/verify_engine.rs`)**:
   - Parallelized `vepo compare` and `vepo verify --counterfactual` with content-addressed `(tree_content_digest, command, config)` cell deduplication and bounded worker threads.
   - Implemented and unit-tested `lookup_cached_verdict` (backed by `VepoStore::find_valid_verdict`) as a helper in `verify_engine.rs` with full `vepo.toml` (`setup_cmd`, `readonly_paths`, `sync_files`, `services`) environment binding and strict non-canonical path handling (not yet wired into default `vepo verify` to preserve fresh-run semantics).
4. **CLI Interface (`crates/vepo-cli/src/compute_cmd.rs`)**:
   - Added `vepo compute run`, `vepo compute batch`, `vepo compute stats`, and `vepo compute prune` (human and `--json` output).
5. **macOS Execution Overhead Root-Cause Fix (`crates/vepo-project/src/lib.rs`, `crates/vepo-project/src/mac_skeleton/private.rs`)**:
   - **Root cause of the `Results.md` +39ms/+112ms / 2.37x Python regression**: Vepo unconditionally injected `PYTHONPYCACHEPREFIX=<fresh empty tempdir>`. In CPython, `PYTHONPYCACHEPREFIX` redirects *all* `.pyc` lookups globally — including stdlib and `site-packages` — even when `PYTHONDONTWRITEBYTECODE=1` is set, forcing CPython to re-parse and compile stdlib `.py` files on every launch.
   - **Fix**: Replace unconditional `PYTHONPYCACHEPREFIX` injection with `PYTHONDONTWRITEBYTECODE=1` (preserving explicit caller `PYTHONPYCACHEPREFIX` or `PYTHONDONTWRITEBYTECODE`, clearing `PYTHONPYCACHEPREFIX` in isolated `Diagnostic` runs, and purging any pre-existing `~/Library/Caches/com.apple.python/<slot>` on macOS warm slots).
   - Accelerated `Route::Private` (`mac_skeleton/private.rs`) with a self-healing APFS CoW base tree cache (`private-bases/<repo_hash>/<oid>`) and parallel `rayon` input checks.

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
| `/usr/bin/true` | 3.88 | 38.99 | +35.11 | — |
| `python3 -S -c pass` | 20.40 | 58.59 | +38.19 | +3.08 ms |
| `python3 -c pass` | 25.60 | 63.75 | +38.15 | **+3.04 ms** (down from +39 ms) |
| `python3` stdlib imports | 46.66 | 82.33 | +35.67 | **+0.56 ms** (down from +1,106 ms) |

### 2. Ten Competing Implementations (K Scaling at J=4, 3 Repeats)

| K | Git Fresh (ms) | Git Warm (ms) | Git Manual Cache (ms) | Vepo Cold (ms) | Vepo Warm Re-verify (ms) | Vepo Marginal K+1 (ms) | Speedup vs Git Warm | CPU Speedup | Correctness |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 1 | 838.0 | 823.4 | 854.0 | 762.6 | 18.5 | 173.5 | **1.08x** | 0.90x | PASS |
| 3 | 898.1 | 859.2 | 877.0 | 853.9 | 21.2 | 171.2 | **1.01x** | 2.13x | PASS |
| 5 | 1788.3 | 1705.7 | 1266.8 | 928.9 | 23.8 | 173.5 | **1.84x** | 2.89x | PASS |
| 10 | 2837.1 | 2559.9 | 1674.1 | 1119.8 | 100.9 | 167.5 | **2.29x** | **4.06x** | PASS |

### 3. Concurrency Scaling (K=10, 40 Logical Tasks)

| Jobs (J) | Git Warm Wall (ms) | Git Manual Cache Wall (ms) | Vepo Cold Wall (ms) | Git Warm CPU (ms) | Vepo Cold CPU (ms) | Redundant Avoided | Wall Speedup | CPU Speedup |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8228.6 | 4318.5 | 2139.9 | 7459.0 | 1872.8 | 27/40 (67.5%) | **3.85x** | **3.98x** |
| 2 | 4088.6 | 2389.7 | 1389.4 | 7415.9 | 1923.2 | 27/40 (67.5%) | **2.94x** | **3.86x** |
| 4 | 2518.4 | 1669.1 | 1086.4 | 7812.6 | 1968.0 | 27/40 (67.5%) | **2.32x** | **3.97x** |
| 8 | 2030.8 | 1448.9 | 1018.5 | 10361.4 | 2329.5 | 27/40 (67.5%) | **1.99x** | **4.45x** |

### 4. Divergent Revisions, Multi-Variant Builds & Early Cutoff (J=4)

| System | Wall Median (ms) | CPU Median (ms) | Notes |
|---|---:|---:|---|
| `git-worktree-warm` | 2723.7 | 9127.4 | Full rebuild per candidate |
| `git-worktree-manual-cache` | 2354.2 | 6402.1 | Single clean-`main` cache only |
| `vepo-compute-batch` | **1812.3** | **3170.3** | **1.50x** vs git-warm, **1.30x** vs manual-cache; 6 early cutoffs; rebased candidate hit in **17.8 ms**; 11/11 exact equivalence |

### 5. Where Performance Regresses & Storage Overhead

- **Zero-sharing tiny-task regression**: When 10 candidates have **0% shared work** and every task takes only ~5 ms, Vepo's per-job CoW workspace setup, hashing, and cache bookkeeping take **785.5 ms** vs Git Warm's **487.1 ms** (**1.61x slower**). Shared computation wins decisively whenever shared build/check work exceeds ~10–15 ms per job, and regresses on unshared micro-tasks.
- **Storage overhead (APFS physical blocks vs logical bytes)**:
  - `.vepo/compute/` (multi-variant cache): **216.0 KiB physical** (52.8 KiB logical, 67 files)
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
1. **Cross-platform observed-input tracing**: `InputSpec::Observed` currently hashes all non-ignored files unless a trace is supplied (as Linux FUSE `vfs_engine` does). Adding lightweight macOS EndpointSecurity / FSKit / `fs_usage` or `ptrace`/`fanotify` observation will unlock automatic minimal dependency discovery on macOS without declarative prefixes.
2. **Persistent daemon / warm runner to cut the ~35 ms CLI launch floor**: Single-command `vepo run --no-capture` still pays ~35 ms for Rust CLI startup, SQLite open, and private checkout setup. A persistent local compute worker daemon (keeping `VepoStore`, `BaseMerkleCache`, and warm CoW slots resident) would bring single-invocation overhead close to ~3–5 ms.
3. **Remote / team-shared CAS & action cache**: The content-addressed `(recipe_digest, input_digest) -> artifact_digest` protocol is ready for HTTP/S3/gRPC remote caching so CI and developer machines share builds seamlessly.
4. **Incremental compiler-state seeding**: Extending artifacts from read-only outputs to copy-on-write seeded incremental state (e.g., `.tsbuildinfo`, `target/`, `.pytest_cache/`) would further shrink unique-work execution times.
