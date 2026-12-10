# 01 — Projection Mechanisms (Empirical Benchmarks on macOS)

> **Hypothesis tested:** How fast can we materialize a runnable POSIX "virtual checkout" on macOS without hitting the metadata cliff of CoW clones or the I/O cliff of userspace filesystems (FUSE / loopback NFS)?

## Test Environment & Target

- **Host:** macOS 15.0 (`arm64`, APFS). Note: Apple's public **FSKit** API requires macOS 15.4+, so FSKit is not universally available on macOS 15.0–15.3.
- **Target Repo:** `/Users/tyler/repos/barry` — a real 42-package `pnpm` TypeScript monorepo.
  - **Total inodes:** `145,005` (`14,731` dirs, `126,321` files, `3,953` symlinks)
  - **Inside `node_modules`:** `81,622` inodes (56% of the repo)
  - **Git-tracked source files:** `4,184` files (< 3% of total inodes)
  - **Source + compiled `dist/` (excluding `.git`, `.pnpm-store`, `venv`, `node_modules`):** `16,645` files

---

## Benchmark Results

| Strategy | Cold Create | Cleanup (`rm -rf`) | Total Cycle | Inodes Created | Cross-Workspace `vitest` | Host Write Safety |
|---|---:|---:|---:|---:|---|---|
| **`cp -c -R`** (standard CoW clone) | **68,102 ms** | **28,401 ms** | **96.5 s** | ~145,005 | Yes | Full copy |
| **Direct `clonefile(2)` syscall on dir** | **4,926 ms** | **26,525 ms** | **31.5 s** | ~145,005 | Yes | Full copy |
| **Naive Sparse Symlink Tree** (5 dirty files) | **17–40 ms** | **~2.3 s** | **~2.3 s** | 81–136 | **NO** (fails) | **UNSAFE** without sandbox |
| **Tracked + `dist/` `clonefile` + Shallow `node_modules`** | **3,736 ms** | **3,193 ms** | **6.9 s** | ~17,200 | **YES** (catches cross-pkg mutation) | **SAFE** with `sandbox-exec` |
| **Warm Skeleton + Delta Swap** (1–5 changed files) | **2.75 ms** | **< 3 ms** (revert) | **~5 ms** | 1–5 | **YES** | **SAFE** with `sandbox-exec` |

---

## Key Empirical Discoveries

### 1. CoW Clones Fail on *Both* Creation and Deletion
- `cp -c -R` took **68.1 seconds** on a 145k-inode monorepo because it walks and duplicates metadata file-by-file in userspace.
- Calling macOS's `clonefile(2)` syscall directly on the directory is **14x faster** (`4.93 s`), **but `rm -rf` still takes 26.5 seconds** because APFS must unlink all 145,005 directory entries.
- Any design that creates and deletes full CoW clones per test run is dead on arrival for monorepos.

### 2. Why Naive Sparse Symlink Trees Break Real Toolchains
Materializing only the ancestor directories of dirty files and symlinking untouched sibling directories takes **17 ms**, but breaks in three concrete ways we observed live:
1. **Lockfile refusal:** `pnpm` explicitly refuses symlinked lockfiles (`Refusing to read or write symlinked lockfile at .../pnpm-lock.yaml`).
2. **Hoist directory refusal:** `pnpm` refuses a symlinked `node_modules` (`workspace hoist directory is not a real directory`).
3. **`realpath()` escape:** When `engine/core/src` is a symlink to `<base>/engine/core/src`, Node/Vite resolves `realpath()` back to `<base>`, escaping the virtual checkout and breaking cross-workspace ESM imports (`@barry-rocks/sdk`).

### 3. Unsandboxed Symlinks Silently Corrupt the Host Repo
During testing, running `pnpm exec` inside an unsandboxed symlinked checkout followed directory symlinks and **rewrote workspace symlinks inside the host repo's `node_modules/`**.
- **Fix verified:** macOS Seatbelt (`sandbox-exec`) evaluates `(deny file-write* (subpath "<base-repo>"))` *after* symlink resolution. Any write attempting to traverse a symlink into `<base>` fails closed with `Operation not permitted` at **zero I/O overhead**.

### 4. Shallow `node_modules` + Real Source Inodes Works at Native APFS Speed
- Over 99% of `node_modules` inodes live inside immutable `node_modules/.pnpm/` (`81,000+` inodes -> **1 symlink**).
- By creating real `node_modules/` directories with relative workspace symlinks preserved, ephemeral local `.vite`/`.cache` dirs, and real APFS `clonefile` inodes for source + `dist/`:
  - **Zero `realpath()` escapes.**
  - **Cross-workspace mutations work:** Sabotaging `sdk/dist/bounds/merge-bounds.js` in the virtual checkout was immediately caught by `engine/core/src/bounds/tool-guards.test.ts` running under `sandbox-exec`.
  - **Native APFS I/O speed:** Zero FUSE/NFS context-switch or attribute-caching overhead.

### 5. The "Warm Skeleton + Delta Swap" Insight
If `vepo` maintains a tiny pool of pre-built skeletons (1–N per base commit):
- Projecting a Delta (`Δ`) onto a warm skeleton takes **~2.75 ms** (unlink + write only the N changed files).
- Resetting the skeleton back to clean Base takes **< 3 ms** (unlink changed files + `clonefile` originals back from Base; delete any newly created files).
- **Zero `rm -rf` penalty in steady state.**

---

## Remaining Open Questions for Projection

1. **Linux / MicroVM `overlayfs`:** On Linux (or a lightweight Linux microVM on macOS), kernel `overlayfs` + mount namespaces gives **~1 ms cold creation**, **canonical path invariance** (fixing hardcoded `.venv` / CMake paths), and **network namespaces** (port isolation). Should `vepo` define a pluggable `Projector` interface with both a native macOS `WarmSkeletonProjector` and a Linux `OverlayFSProjector`?
2. **Stale `dist/` across packages:** Editing `sdk/src/foo.ts` does not automatically update `sdk/dist/foo.js` unless `tsc`/build runs. How should `vepo` track derived build artifacts per Delta vs. sharing Base's `dist/`?
3. **Non-JS ecosystems:** How does the shallow-dependency trick generalize to Rust (`target/`), Python (`.venv`), and Go (`vendor/` / module cache)?
