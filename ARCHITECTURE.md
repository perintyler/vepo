# `vepo` Architecture

> Grounded in empirical benchmarks: [`research/01`–`09`](research/) (there is no `07`), with later studies in the named folders beside them.

## Core Thesis

`vepo` is a standalone, high-performance **Rust** primitive that splits a code workspace into two independent, composable planes (see [GOAL.md](GOAL.md)):

1. **Change Representation (`vepo-delta`)** — Immutable, content-addressed, semantically lifted **Deltas** with algebraic composition, first-class conflicts, O(1) forking/rewinding, and zero-checkout direct read/search/edit.
2. **Execution Projection (`vepo-project`)** — Ephemeral, native-speed POSIX **Virtual Checkouts** with pluggable OS backends, kernel-enforced host write safety, and split-plane write-back (Source → Delta, Artifacts → Cache).

---

## System Overview

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                         Interfaces & Callers                            │
│   vepo CLI   │   vepo MCP Server (0-checkout + run)   │   Rust crates   │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────────────┐
│                         vepo-delta (Core)                               │
│  ┌─────────────────────┐  ┌──────────────────────┐  ┌────────────────┐  │
│  │  CAS + SQLite WAL   │  │  Tree-sitter Lifter  │  │ Delta Algebra  │  │
│  │  • BLAKE3 + zstd    │  │  • Tier 1: CST Ops   │  │ • compose(Δ[]) │  │
│  │  • Append-only DAG  │  │  • Tier 2: Anchored  │  │ • Conflicts    │  │
│  │  • Turn provenance  │  │  • Tier 3: Raw Blob  │  │ • Rebase/Undo  │  │
│  └─────────────────────┘  └──────────────────────┘  └────────────────┘  │
│  ┌────────────────────────────────────┐  ┌───────────────────────────┐  │
│  │ Direct Mode (0-Checkout Engine)    │  │ Git Bridge (gix/plumbing) │  │
│  │ • Virtual read/glob/grep/symbols   │  │ • Import HEAD / snapshot  │  │
│  │ • Shared Base index + Δ overlay    │  │ • Export commits/branches │  │
│  └────────────────────────────────────┘  └───────────────────────────┘  │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │  project(Base, Δ[]) / lift_writeback()
┌───────────────────────────────▼─────────────────────────────────────────┐
│                    vepo-project (Virtual Checkouts)                     │
│  ┌──────────────────────────┐  ┌─────────────────────────────────────┐  │
│  │ LinuxOverlayProjector    │  │ MacWarmSkeletonProjector            │  │
│  │ • Kernel overlayfs       │  │ • Parallel clonefile(2) warm pool   │  │
│  │ • unshare(CLONE_NEWNS)   │  │ • Shallow dep trees (.pnpm -> 1 ln) │  │
│  │ • Canonical path mount   │  │ • macOS Seatbelt write-guard        │  │
│  │ • O(changed) upper/ diff │  │ • ~2ms delta swap & revert          │  │
│  └──────────────────────────┘  └─────────────────────────────────────┘  │
│  ┌──────────────────────────┐  ┌─────────────────────────────────────┐  │
│  │ MacMicroVMProjector      │  │ Split-Plane Write-Back & Hooks      │  │
│  │ • VirtioFS + Linux VM    │  │ • Source Plane -> auto-lift into Δ  │  │
│  │ • Full canonical paths   │  │ • Artifact Plane -> per-Δ cache     │  │
│  │   (.venv, CMake, netns)  │  │ • Virtual .env + mount/exit hooks   │  │
│  └──────────────────────────┘  └─────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

`vepo-delta` names the change-representation plane, not a crate. It is implemented by `vepo-core`, `vepo-lift`, `vepo-direct` and `vepo-git` (see [section 4](#4-workspace-crate-layout)). The diagram shows the original three projectors. `vepo-project` has since gained `MacFSKitProjector`, `RemoteOverlayProjector` (`--backend remote`), `PluginProjector` (`--backend plugin:<cmd>`) and the Linux FUSE engine behind `vepo run --virtual`.

---

## 1. Implementation Language & Performance Targets

**Language:** **Rust** (single static binary + embeddable workspace crates).

- **Hashing:** `blake3` (multi-GB/s content addressing).
- **Storage:** `rusqlite` (SQLite WAL mode for DAG/op-log/metadata) + zstd-compressed CAS blob store.
- **Parsing:** Native `tree-sitter` C/Rust bindings (target: **< 0.5 ms/file** parse + lift).
- **Parallelism:** `rayon` for multi-threaded `clonefile(2)` skeleton builds and parallel lifting.
- **Git:** `gix` (gitoxide) / direct Git object plumbing for zero-checkout Base reads and clean export.

### Hard Performance Targets

| Operation | Target |
|---|---:|
| Create / fork / rewind a Delta | **< 1 ms** |
| Lift a raw edited source file into Tier-1 semantic ops | **< 0.5 ms / file** |
| Compose `N` Deltas (`Δ1 ⊕ Δ2 ⊕ ... ⊕ ΔN`) in memory | **< 5 ms** |
| Project Delta onto Linux `overlayfs` (cold) | **< 5 ms** |
| Project Delta onto macOS Warm Skeleton | **< 3 ms** |
| Build macOS Warm Skeleton cold (16k source+dist files, parallel Rust) | **< 500 ms** |
| Cleanup ephemeral Linux `overlayfs` / revert macOS Warm Skeleton | **< 10 ms** |

---

## 2. `vepo-delta`: Tiered Semantic Delta Engine

### 2.1 Data Model
- **Base:** Immutable reference to a repo state, `BaseRef { repo_root, git_oid }`.
- **Delta (`Δ`):** Immutable, BLAKE3-addressed DAG node:
  - `id: DeltaId`
  - `parents: Vec<DeltaId>` (supports linear chains, forks, and composed merges)
  - `base: BaseRef`
  - `ops: Vec<DeltaOp>`
  - `conflicts: Vec<Conflict>`
  - `provenance: Provenance` (`author`, `session_id`, `turn`, `message`, `created_at`, `extra`)

### 2.2 Tiered Operations (Never Crashes, Never Loses Fidelity)
Every file mutation is lifted to the highest valid tier:

1. **Tier 1 — Commutative Structural Ops (Tree-sitter CST):**
   - Supported languages at launch: **TypeScript/JavaScript**, **Rust**, **Python**, **Go**, plus **JSON/TOML/YAML** key-path ops. Ruby, Swift, Vue single-file components, ERB templates and Jupyter notebooks were added later.
   - **Leading trivia binding:** Contiguous docstrings/JSDoc comments immediately preceding a declaration are bound to that symbol as separate sub-keys (`decl:foo#doc` vs `decl:foo#body`) so doc edits commute with body edits.
   - **Import merging:** Keyed by `(module, imported_symbol)` so two agents importing different symbols from the same module merge cleanly.
   - **Commutative unordered collections:** `AddImport`, `RemoveImport`, `AddDecl`, `RemoveDecl`, `ReplaceDecl { symbol, base_hash, text }`, `ReplaceDoc`, `SetKey`, `DeleteKey` (the `OpKind` variants in `crates/vepo-core/src/types.rs`).
   - **Order-sensitivity guard:** Side-effectful top-level statements (Python scripts, JS module init) fall back to ordered placement when dependencies exist.
2. **Tier 2 — Anchored Hunk / Context Ops:**
   - For Markdown, SQL, shell scripts, and non-AST text: content-addressed surrounding anchors with 3-way merge fallback.
3. **Tier 3 — Content-Addressed Blob / FS Ops:**
   - Automatic fallback whenever `tree.root_node().has_error()` (broken mid-edit syntax), binary files, file creation/deletion, renames, or permission/symlink changes.

### 2.3 Algebraic Composition & First-Class Conflicts
`compose(Δ1, Δ2, ..., ΔN)` is a pure, deterministic function:
- Independent ops across files or disjoint Tier-1 keys commute with **zero conflicts**.
- Incompatible ops on the same `(path, key)` produce a **first-class `Conflict` record** (`id`, `path`, `key`, `reason`, `sides: Vec<ConflictSide { delta_id, op }>`) stored inside the composed Delta—never injecting `<<<<<<<` markers into files.
- Conflicts can be inspected (`vepo conflicts`), resolved by a human or resolver agent (`vepo resolve`), or ignored for non-conflicting subsets.

### 2.4 Direct Mode (Zero-Checkout Authoring)
Agents using `vepo` CLI/SDK/MCP can read, glob, grep, inspect symbols, and apply edits directly against `View(Base, Δ)`:
- Reads resolve `Δ` first, falling back to `Base` (or Git object store).
- Search (`grep` / `symbols`) runs against a shared pre-built index of `Base` overlaid with the tiny set of files touched by `Δ`—1× memory across 20 parallel agents.

---

### 2.5 Store Durability

The store is SQLite in WAL mode with `synchronous = NORMAL`, plus content-addressed blobs under `.vepo/objects`. Each CLI command is a short-lived process. Checkpointing the WAL when every process exits cost four `fsync`s per command (the WAL, the database and the directory), so commands set `SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE` and leave the WAL in place. SQLite folds it back into the database as it grows (`wal_autocheckpoint = 1000` pages, about 4 MB), and `vepo gc` checkpoints and truncates it explicitly.

That alone does not bound the file. The checkpoint position lives in the `-shm` file, which SQLite rebuilds when a process is the first to open the database, so a run of commands that each commit once never rewinds the log. Every open therefore checks the WAL size, and when it exceeds 2 MiB (`WAL_RESTART_BYTES` in `crates/vepo-core/src/store.rs`) runs `wal_checkpoint(TRUNCATE)` before doing its own work. Read-only opens (`vepo read`, `list`, `status`) do this through a separate short-lived writable connection. The attempt is best effort: it gives up at once if another process holds the database or the store is not writable, and the next open tries again.

What this means for losing data:

- **The process crashes or is killed** (including `SIGKILL`): nothing committed is lost, because committed transactions are already in the WAL file. `store_wal_survives_process_kill_and_gc_checkpoints_it` in `crates/vepo-cli/tests/e2e.rs` covers this.
- **The OS crashes or power is lost:** transactions committed since the last checkpoint can be lost, because the WAL has not been `fsync`ed. The database stays consistent, since SQLite rolls back to the last durable state. This matches `synchronous = NORMAL` semantics and Git's default (`core.fsync` off). Before this change the window closed when each command exited; now it closes at the next checkpoint (automatic, the 2 MiB rewind above, or `vepo gc`).
- **Content blobs** are written before the transaction that references them, and `vepo gc` sweeps only blobs no committed Delta references. A lost transaction therefore leaves at most unreferenced blobs, never a Delta pointing at a missing blob.

Run `vepo gc` to force everything to disk, for example before taking a machine offline.

### 2.6 Git publication

Export and landing share [one tree builder](crates/vepo-git/src/tree.rs). It projects each touched path to deletion or an exact Git entry with a mode and object ID. Ordinary append merges those entries against the destination tip and comparison base. Only regular files participate in text merges. An explicit, already integrated merge must account for changes relative to both parents.

The builder removes old leaves before installing replacements, then compares the actual Git tree with the requested edits. Every changed leaf must have been requested. Every request missing from the diff must already be satisfied. This catches an editor implicitly discarding a file when adding its child, while allowing an explicit removal followed by that replacement. Failure can leave unreferenced Git objects. No candidate ref moves, and the original Delta remains readable. Strict landing still verifies the actual candidate independently.

An export marker records whether the checked result came entirely from the Delta or incorporated a branch tip. Only the former can justify rebuilding a descendant from its base. A mixed result must preserve independent work. Older three-line markers still identify the prior export but cannot skip validation or authorize replacing the tip. The first append after upgrade can require explicit integration if both sides changed the same content.

## 3. `vepo-project`: Pluggable Virtual Checkouts

A `Projector` trait materializes any `View(Base, Δ[])` into a runnable POSIX directory, executes a command with write isolation, and returns the exact post-run filesystem mutations:

```rust
pub trait Projector {
    fn mount(&self, view: &VirtualView<'_>, opts: &MountOpts) -> Result<MountedCheckout, ProjectError>;
    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        extra_env: &BTreeMap<String, String>,
        readonly_paths: &[String],
    ) -> Result<ExecReport, ProjectError>;
    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError>;
    fn unmount(&self, checkout: MountedCheckout) -> Result<(), ProjectError>;
    // plus provided methods: execution_site, use_host_port_overrides,
    // can_quarantine_capture, auxiliary_files, inputs_changed
}
```

The trait is defined in `crates/vepo-project/src/lib.rs`.

### 3.1 `LinuxOverlayProjector` (Primary / Gold Standard)
- Mounts kernel `overlayfs` (`lowerdir=<base>`, `upperdir=<delta_upper>`, `workdir=<work>`) **directly over `<base>`** inside a private mount namespace (`unshare(CLONE_NEWNS)`).
- Optional network namespace (`CLONE_NEWNET`) for zero-collision localhost ports.
- **Canonical path invariance:** Hardcoded absolute paths (`.venv`, CMake, native addons) work transparently.
- **O(changed) write capture:** Kernel directs all writes and whiteouts strictly to `upperdir/`.

### 3.2 `MacWarmSkeletonProjector` (Native macOS — Zero VM)
- Maintains one pool of numbered Slot directories (`slot-N`) per repository, shared across Git bases and built with parallel Rust `clonefile(2)`. Concurrent runs lease disjoint Slots with `flock`. (The original design kept an LRU pool per `(repo, base_oid)`; `vepo gc` still removes those legacy `<base12>` directories.)
- Ecosystem-aware shallow dependency projection:
  - **Node/pnpm:** Real `node_modules/` dirs, relative workspace symlinks preserved, `.pnpm/` as 1 symlink (81k inodes → 1), local ephemeral `.vite`/`.cache`.
  - **Rust:** Each Slot gets its own `CARGO_TARGET_DIR` under `~/.cache/vepo/cargo-target/<repo_hash8>/slot-N`, seeded by a CoW clone of the primary checkout's `target/` or a sibling Slot's directory (`crates/vepo-project/src/cargo_target.rs`).
  - **Python:** `.venv` / `venv` is cloned into the Slot copy-on-write and the repository paths embedded in it are rewritten to the Slot (`crates/vepo-project/src/python_venv.rs`). Other hardcoded-path ecosystems such as CMake need `--backend mac-vm`. Nothing routes to it automatically.
- **Delta swap:** Unlink + write only the N files in `Δ` (**< 3 ms**); revert via `clonefile` from Base (**< 3 ms**).
- **Kernel write safety:** Runs all commands under macOS Seatbelt (`sandbox-exec`) denying `file-write*` on `<base>`.

### 3.3 `MacMicroVMProjector` (Full Canonical Paths on macOS)
- Uses a running Lima VM, selected explicitly with `--backend mac-vm --vm <name>` (never auto-selected), sharing `<base>` read-only over VirtioFS and running `LinuxOverlayProjector` inside the guest—giving macOS users 3 ms `overlayfs`, canonical paths for `.venv`/CMake, and isolated network namespaces.

### 3.4 Split-Plane Write-Back & Artifact Cache
On command exit, `RawWriteSet` is classified by `.gitignore` + ecosystem rules:
- **Source Plane** (tracked or non-ignored files, e.g., agent edits, `prettier --write`, codegen) → **automatically lifted via Tree-sitter** into new operations on `Δ`.
- **Artifact Plane** (ignored build outputs/caches, e.g., `dist/`, `target/`, `.vite/`, `.pytest_cache/`) → **never enters `Δ`**; stored in a per-Delta artifact directory, `.vepo/artifacts/<delta_id>/` (a run falls back to the nearest ancestor's directory), so incremental builds stay warm across turns. `vepo gc` removes directories of Deltas that are no longer a ref tip.

### 3.5 Runtime Virtualization Hooks
- **Synthesized `.env`:** Virtual overlay can project a per-checkout `.env` without touching the host `.env`.
- **Lifecycle hooks:** `on_mount` / `on_teardown` hooks (`[hooks]` in `vepo.toml`, or `vepo run --on-mount` / `--on-teardown`) allow external tools to allocate isolated ports, DB branches, or containers without bloating `vepo` core.

---

## 4. Workspace Crate Layout

```text
vepo/
├── Cargo.toml                  # Rust workspace
├── crates/
│   ├── vepo-core/              # CAS (BLAKE3+zstd), SQLite WAL DAG, Delta types, compose()
│   ├── vepo-lift/              # Tree-sitter CST lifters (TS/JS, Rust, Python, Go, Ruby, Swift, JSON/TOML/YAML, Vue, ERB, ipynb)
│   ├── vepo-direct/            # Zero-checkout read/glob/grep/symbol engine over Base ⊕ Δ
│   ├── vepo-git/               # Git import/export bridge
│   ├── vepo-project/           # Projector trait, Split-Plane Write-Back, Artifact Cache
│   │   ├── src/linux_overlay.rs    # Kernel overlayfs + mount/net namespaces
│   │   ├── src/mac_skeleton.rs     # Parallel clonefile(2) Warm Skeleton + shallow deps + Seatbelt
│   │   ├── src/mac_vm.rs           # VirtioFS + in-guest overlayfs bridge (Lima)
│   │   ├── src/mac_fskit.rs        # macOS FSKit mount (see docs/VFS_ARCHITECTURE.md)
│   │   ├── src/vfs_engine.rs       # Copy-on-write engine shared by FSKit and Linux FUSE
│   │   └── src/compute/            # Shared computation (see docs/SHARED_COMPUTATION.md)
│   ├── vepo-cli/               # `vepo` CLI binary
│   └── vepo-mcp/               # MCP server exposing Direct + Projected modes to coding agents
└── research/                   # Empirical benchmarks & validation notes (01–09, no 07) and later studies in named folders
```

---

## 5. Build Milestones (Closed-Loop Validation at Every Step)

- **M1 — `vepo-core` + `vepo-lift`:** CAS + SQLite DAG + Tree-sitter CST lifters (TS/JS, Rust, Python, Go, JSON) with leading-trivia binding, import merging, algebraic `compose()`, first-class conflicts, and sub-ms benchmarks.
- **M2 — `vepo-project` (macOS Warm Skeleton + Linux `overlayfs`):** Both native projectors working end-to-end with split-plane write-back, artifact caching, and `sandbox-exec` / mount-namespace isolation—validated against a real 42-package TypeScript monorepo (`vitest`), Rust (`cargo`), and Python (`.venv`) suites.
- **M3 — `vepo-direct` + `vepo-git`:** Zero-checkout `read`/`grep`/`ls`/`symbols`/`edit` over `Base ⊕ Δ`, plus lossless Git branch/commit export.
- **M4 — `vepo-cli` + `vepo-mcp` + Speculative Verifier:** Full ergonomic CLI, MCP server for stock/custom agents, virtual `.env` & lifecycle hooks, and `vepo verify Δ1 Δ2 ... -- <cmd>` for continuous multi-agent integration.
- **M5 — `MacMicroVMProjector` & Hardening:** VirtioFS + Linux guest `overlayfs` bridge on macOS, stress-testing 20+ concurrent agents, and full benchmark suite.
