# 05 — Linux Kernel `overlayfs` Benchmark & Cross-Experiment Synthesis

> **Hypothesis tested:** How does Linux kernel `overlayfs` + private mount namespaces (`unshare -m`) compare head-to-head against our macOS projection strategies—especially on O(1) creation, cleanup, canonical path invariance (Python `.venv`), and write-back capture?

---

## Experiment Setup

- **Environment:** Linux `arm64` inside Lima VM (`ext4`), 5,000-file synthetic `node_modules` + Python `.venv` with hardcoded absolute `#!` shebang and editable `.pth` file.
- **Mechanism:** `mount -t overlay overlay -o lowerdir=<repo>,upperdir=<upper>,workdir=<work> <repo>` executed inside a private mount namespace (`unshare -m`), projecting `upper` **directly on top of the exact canonical `<repo>` path**.

---

## Empirical Results

| Metric | Linux Kernel `overlayfs` + `unshare -m` | macOS Warm Skeleton + Shallow `.pnpm` | macOS `clonefile(2)` (145k inodes) | macOS `cp -c -R` (145k inodes) |
|---|---:|---:|---:|---:|
| **Cold create / mount** | **3.0 – 9.0 ms** (O(1)) | `3,736 ms` cold / `2.75 ms` warm | `4,926 ms` | `68,102 ms` |
| **Cleanup (`rm -rf`)** | **7.26 ms** (O(changed)) | `< 3 ms` revert / `3,193 ms` full | `26,525 ms` | `28,401 ms` |
| **Python `.venv` console scripts** | **WORKS (`FROM_DELTA_A` / `FROM_DELTA_B`)** | **SILENT BUG** (runs stale host code) | **SILENT BUG** | **SILENT BUG** |
| **Write-back detection** | **O(changed)** — kernel writes *only* to `upper/` | Needs diff/stat scan of skeleton | Needs `git status` scan | Needs `git status` scan |
| **Host write safety** | **Kernel-enforced** (lowerdir read-only) | **`sandbox-exec`** required | Full copy | Full copy |
| **I/O speed** | **Native kernel page cache** | **Native APFS** | Native APFS | Native APFS |

### Operational Nuance Caught
- On Ubuntu 24.04+, AppArmor blocks unprivileged `unshare -r` (`write failed /proc/self/uid_map: Operation not permitted`) by default.
- Mounting `overlayfs` in a mount namespace therefore requires either `CAP_SYS_ADMIN` (e.g., a tiny local daemon / helper), a configured AppArmor profile for `vepo`, or running inside a managed Linux VM where the runtime already holds namespace privileges.

---

## Synthesis: What All 5 Experiments Prove

Across `01` through `05`, we tested our core assumptions against real toolchains (`pnpm`, `vitest`, `cargo`, Python `.venv`, `git apply`/`diff3`, `tree-sitter`, APFS `clonefile`, macOS `sandbox-exec`, and Linux `overlayfs`). Here is what survived contact with reality:

### 1. The Core Split Is Validated
Separating **Change Representation (Deltas)** from **Execution Projection (Virtual Checkouts)** is not just cleaner conceptually—it solves concrete, measured bottlenecks:
- **Authoring & Composition** stays in the **Delta Engine**: kilobytes of data, **~1.4 ms/file** to lift raw POSIX edits into commutative Tier-1 Tree-sitter operations (`add_import`, `add_decl`, `replace_decl`), with graceful Tier-3 fallback on broken mid-edit syntax and non-code files.
- **Stock Agents Work Out of the Box:** Because the Tree-sitter diff-lifter runs in ~1.4 ms/file on raw file writes, `vepo` does *not* force agents to adopt custom edit tools to gain commutative deltas.
- **Execution** stays in a **Pluggable Projector**:
  - **Linux (native or VM):** Kernel `overlayfs` + mount namespaces is the clear gold standard (**3 ms** cold mount, **7 ms** cleanup, canonical path invariance fixing `.venv`/CMake, O(changed) write-back capture from `upper/`).
  - **macOS (bare host, no VM):** **Warm Skeleton + Shallow `.pnpm` + `sandbox-exec`** is the clear native winner (**2.75 ms** delta swap, native APFS speed, zero FUSE/NFS cliffs)—with the known caveat that hardcoded-path ecosystems (Python `.venv`, CMake) need either path-rewriting or the Linux VM projector.

### 2. Why Neither Side Alone Is Enough
- **Delta Algebra without Fast Virtual Checkouts** misses semantic false negatives (e.g., Agent A renames an export while Agent B calls the old name—0 syntactic conflicts, broken build).
- **Virtual Checkouts without Delta Algebra** (like `AgentFS` or `LayerFS`) give you isolated sandboxes, but leave you stuck with raw byte overlays and Git `diff3` conflict hell when combining N parallel agents.

### 3. Clean Architectural Shape for `vepo`

```text
  vepo-delta (Core Library — pure, OS-agnostic)
  ├── Store: SQLite + CAS blobs + append-only Op Log
  ├── Lifter: Tree-sitter CST (Tier 1) + Anchor/Span (Tier 2) + Blob (Tier 3)
  ├── Algebra: compose(ΔA, ΔB) -> ComposedDelta + structured Conflicts
  └── Git Bridge: import from HEAD, export clean commits/branches

  vepo-project (Pluggable Execution Backends)
  ├── LinuxOverlayProjector (kernel overlayfs + mount/net namespaces — O(1), canonical paths)
  ├── MacWarmSkeletonProjector (APFS clonefile skeleton + shallow deps + sandbox-exec)
  └── Split-Plane Write-Back (Source mutations -> lift to Δ; Artifacts -> per-Δ cache)
```

---

## Decisions Now Ready to Make (With Real Data)

With the unknowns empirically resolved, we have clear data to choose:
1. **Implementation language:** Rust (single fast binary, native `tree-sitter` C bindings, direct `clonefile(2)` / `mount(2)` / `unshare(2)` syscalls, SQLite embedded) vs. Go / TypeScript.
2. **First projector to build in v0.1:**
   - Start with `LinuxOverlayProjector` (cleanest semantics, works in Linux CI/containers/VMs) + `MacWarmSkeletonProjector` (works natively on bare macOS with zero VM dependency)?
3. **First end-to-end vertical slice:**
   - `vepo init` → `vepo delta new a` / `b` → `vepo run a -- <cmd>` (auto-lifts writes into `a`) → `vepo compose a b` → `vepo run a+b -- <test>` → `vepo export a+b` to Git.
