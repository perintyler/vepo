# VFS North Star Architecture (macOS 15.4+ FSKit / Linux FUSE+OverlayFS)

## What Phase 2's Leased-Slot Benchmark Proved
On Apple Silicon with 5,000 tracked files (`e345294`):
- **Unleased warm `vepo run`:** `132.2 ms` (`737 ms` with full-tree capture)
- **Leased `vepo lease` + FSEvents journal:** `57.7 ms` single command, **`115.1 ms` 4-agent parallel wave** (**17.6× faster** than the `2.03 s` baseline)
- **Filesystem scanning cost inside a lease:** **`0 ms`** (remaining ~50 ms is fixed macOS process + `sandbox-exec` spawn).

## Where a Native VFS Still Adds Unique Value
Because leased slots already eliminate per-command tree scanning for CLI/agent execution, the native VFS backend is scoped specifically to what skeleton slots still cannot do:
1. **Zero-copy persistent IDE mounts** (VS Code, Cursor, Zed, JetBrains) with zero initial skeleton directory cloning and zero duplicate disk inodes.
2. **Instant in-place Delta switching** inside a single open editor window (re-pointing the virtual root without reopening windows or re-indexing `node_modules`).

## Target Backend Interfaces (macOS + Linux Only)
- **Linux (`fuse-overlay`):** Combine `fuser` (read-only virtual lower backed by `VirtualView`) with kernel OverlayFS upper/work dirs inside an unprivileged mount namespace (`unshare -r -m`).
- **macOS 15.4+ (`FSKit`):** Package a thin Swift `FSUnaryFileSystem` extension bridging `FSItem` lookup/read/write calls over XPC/Unix socket to `vepo-direct::VirtualView` + `vepo-lift::lift_file`, implementing `vepo_project::Projector` seamlessly alongside `MacWarmSkeletonProjector` and `LinuxOverlayProjector`.
- **Out of Scope:** Native Windows / WSL2 (focusing 100% on first-class macOS and Linux ergonomics).
