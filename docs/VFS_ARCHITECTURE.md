# VFS North Star Architecture (macOS 15.4+ FSKit / Linux FUSE+OverlayFS)

## What Phase 2's Leased-Slot Benchmark Proved
On Apple Silicon with 5,000 tracked files (`e345294`):
- **Unleased warm `vepo run`:** `132.2 ms` (`737 ms` with full-tree capture)
- **Leased `vepo lease` + FSEvents journal:** `57.7 ms` single command, **`115.1 ms` 4-agent parallel wave** (**17.6× faster** than the `2.03 s` baseline)
- **Filesystem scanning cost inside a lease:** **`0 ms`** (remaining ~50 ms is fixed macOS process + `sandbox-exec` spawn).

## Execution mounts

Linux FUSE and macOS FSKit share the Rust copy-on-write engine. Execution mounts use a pinned Git lower layer. They refuse live Delta switching and unsupported dependency setups. The mount label may be a branch name. The execution identity is the selected Delta ID, or `git:<oid>` for an unedited base-only view. This identifies the input before command writes.

- **Linux (FUSE)** supports opt-in source-only leases via `VEPO_LAZY_SLOT=1` (the same variable selects an FSKit lease on macOS, see [LAZY_SLOTS.md](LAZY_SLOTS.md)) and backs the `vepo run --virtual` diagnostics described in [DEPENDENCY_ISOLATION.md](DEPENDENCY_ISOLATION.md#virtual-diagnostics-on-linux). Combining a read-only FUSE lower with a separate kernel OverlayFS upper is a future design.
- **macOS 15.4+ (`FSKit`):** Implemented via:
  - Pure-Rust three-tier CoW `VfsEngine` (`crates/vepo-project/src/vfs_engine.rs`) with `ROOT_INO = 2` (matching `FSItem.Identifier.rootDirectory`), shared source lookup and private writes. The legacy switch protocol is unavailable on execution mounts.
  - Binary-framed Unix domain socket server `VfsSocketServer` (`crates/vepo-project/src/vfs_server.rs`) with `Hello` token auth.
  - `MacFSKitProjector` (`crates/vepo-project/src/mac_fskit.rs`) using a 64 KiB `VEPOFS01` synthetic block device (`hdiutil attach -nomount` + `mount -F -t vepo`), wired as `vepo run --backend mac-fskit` plus `vepo fskit status|ls|switch`. `vepo fskit switch` only applies to legacy unpinned mounts.
  - Swift `FSUnaryFileSystem` extension + host app (`macos/VepoFS/README.md`) targeting macOS 15.4+ SDK (Xcode 16.3+).
- **Out of Scope:** Native Windows / WSL2 (focusing 100% on first-class macOS and Linux ergonomics).
