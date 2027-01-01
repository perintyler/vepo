# Keep a background Slot lease outside its launcher group

A native fixture started a lease from a private launcher process group, wrote a pending file with autosave disabled, then sent SIGHUP to that group. On the clean pin, the launcher and lease shared the group. The hangup terminated the lease. The pending bytes remained on disk and the saved ref stayed at the prior revision, but explicit sync could no longer access the lease.

With the candidate, the launcher exited on the same signal and the background lease stayed active in its own group. The ref still showed the prior revision until explicit sync. Sync then saved the pending edit and a read by the returned full Delta ID matched its bytes. The foreground control retained the caller group and released normally on both builds.

The candidate uses the Unix process-group API already used for other background Vepo processes. Startup still observes the spawned child and can kill or reap it directly on the existing error paths. The fixture covers group-directed hangup. Explicit foreground operation and normal lease release retain their existing behavior. This reproduces a cause of lost lease access in a disposable fixture. The original experimental lease interruption had no captured triggering signal.

- Git base `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`
- Saved candidate `vfr-usability-lease-process-group` at `d7c196cd9e6723be71c273f3964af1a9371128710f33b6ca119d3b1b70af5f47`
- Patch SHA-256 `e134eda8cba587bdc0298476aeacb61efa28b9dc9021c41b2477f9f39092f9d4`
- macOS candidate executable SHA-256 `114b19d577ab6f24dc6a8150194345061f2cf6c9a1e38ab9f7b8b745ec281199`

The patch applies over clean upstream and reproduces both saved files and executable flags. It also applies cleanly in scratch over the current hook-routing candidate. The latter application checks compatibility of the proposed source edits. The native and configured tests target the standalone process-group candidate.

Replay in this directory with Python 3.13, the clean pin and already-built candidate. Use absolute executable paths.

    python3.13 -B replay.py /path/to/pinned-vepo
    python3.13 -B replay.py /path/to/candidate-vepo
    python3.13 -B replay-foreground.py /path/to/candidate-vepo

Each replay creates its own Git repository and process group. The protected research Slot and other sessions remain outside the fixture. Rollback restores the single lease-spawn change and its lifecycle regression.

## Checks

The exact candidate passed the configured check, including formatting, all-target Clippy for the selected CLI crate and exactly one regression. All 34 direct lifecycle tests passed, including lease startup timeout and recovery controls. The native signal replay and the explicit foreground control passed on macOS.
