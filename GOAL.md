# Goal

Bridge the impedance mismatch between agentic code authoring and legacy POSIX execution.

**Code changes** want to be tiny, immutable, composable, forkable **values**—kilobytes, O(1) to create, combine, and rewind, decoupled from disk layout.

**Code execution** (compilers, tests, servers, stock CLIs) demands a **native-speed POSIX directory** with warm dependencies and isolated writes.

`vepo` separates **Change Representation (Deltas)** from **Execution Projection (Virtual Checkouts)** as a standalone primitive—avoiding the trade-off between:

- **Heavy physical copies** (`worktree`, `cp -c`) — fast execution, terrible change algebra and metadata overhead.
- **Slow userspace overlays** (FUSE, loopback NFS) — easy snapshots, no change algebra and I/O cliffs.
- **Pure VCS graphs** (Pijul, `jj`, semantic graphs) — strong change algebra, detached from warm-cache execution.
