# Concurrent lines of work: notes

Run on `vepo-bench` (8 vCPU, 32 GB, btrfs on local NVMe at /work), 15 December 2026, 08:36–09:50 UTC.
vepo 0.1.0 (da5f17b, clean), cargo 1.100.1, git 2.43.0, sccache 0.21.0, ripgrep 14.1.1 as the fixture.

## Files

- `concurrent_build_bench.py`: the harness. The full run used the version with sha256 prefix `6a3c8758f65d`; the
  copy here additionally has `--vepo-trace` (diagnostic only, added afterwards, no change to the measured path).
- `run.sh`: tmux wrapper used on the box. `analyze.py`: paired differences and anomaly listing from `results.json`.
- `results/full1/`: the measured run (`results.json`, `results.md`, `full1.log`, `analysis.txt`).
- `results/smoke/`: N=2 smoke run and the two sabotage runs that had to fail (`sab1` wrong expected output,
  `sab2` one skipped edit). Both failed on line 0 only, for a Git method and a vepo method.
- `results/diag1/`: 12 extra cold starts of `slot-seeded` at N=4, looking for the seed miss seen once in `full1`.

## Method

- Line i (0–7) has its own Delta and equivalent Git commit: one edit in `crates/core/flags/hiargs.rs` carrying the
  tag `[Li v0]`. Steady-state step k (1–5) edits site k mod 3 (core, printer, globset) with tag `[Li vk]`.
  The probe runs the built `rg` three ways so that all three messages are visible. Expected output for all 48
  states comes from one private worktree built alone, in sequence, before any measurement; each expected output
  must contain exactly the tags of its state.
- Cold phase: all N threads released at once; each allocates (worktree add / `vepo slot create`), builds
  (`cargo build --locked --offline`, default jobs) and probes. Steady phase: all N released at once; each does
  five times: write the file in its directory, record it (`git commit -qam` / `vepo slot sync`), build, probe.
- After the steady phase the harness checks, untimed, that HEAD (Git) or the Delta (`vepo read`) holds the edits.
- CPU is system-wide busy time from /proc/stat over the phase (machine otherwise idle), so it includes the
  sccache server and vepo leases. Memory is the peak 0.2 s sample of summed RSS by process name.
- All build output on btrfs: worktree `target/`, the shared target, the sccache cache, and vepo's per-Slot
  targets via `HOME=/work/cb/vhome-full1` for vepo processes. Every per-Slot target directory (all `slot-*`
  siblings and marker files) is deleted before each Slot run; `slot_targets_before_mb` in the JSON records
  what was there when the timed phase began.
- 1 discarded + 5 measured rounds per (method, N); method order rotated by round and by N.

## How the "leftover" states were produced

- `slot-leftover`: before each run, untimed, in the same pool: per-Slot targets deleted; then for i in 0..N-1 a
  Delta `prev i` (core edit tagged `[prev i]`) was created, a Slot opened on it and built, sequentially, all N
  Slots open together so that they occupy slot-0..slot-(N-1). The first built cold (33 crates, 7.2 s); vepo
  seeded the others from a sibling (9 crates, 3.5 s). Then every Slot was removed and the `prev` Deltas dropped.
  The timed phase opened N new Slots on the N lines.
- `wt-retained` (not in the brief; added as the Git counterpart): N worktrees at the `prev i` commits, the first
  built cold, the others given a reflink copy of the first one's `target/` and then built. The timed phase is
  `git checkout --detach <line commit>` in each existing worktree.

## Things that went wrong or look odd

- `wt-shared` (one CARGO_TARGET_DIR) fails verification in the steady phase in every run at N = 2, 4, 8:
  N-1 of N lines get a binary containing another line's printer text at the first steady step. Its cold phase
  verified in every run. See the report.
- `slot-seeded`, N=4, round 4: one of four Slots was not seeded (33 crates compiled, allocate 503 ms) and the
  run took 11.7 s instead of 7.8 s. 1 of 75 seeded Slot allocations in measured rounds. Not reproduced in 48
  further allocations (`diag1`). The foreground seed budget in the source is 3 s, so it was not that timeout.
  Cause unknown.
- `wt-reflink` steady state at N=8 is about 230 ms (2.6%) slower than `wt-plain` and `wt-retained` in every round.
  Unexplained. It is a Git-side difference; no vepo method shows it.
- "Builds that waited on a build-directory lock" counts Cargo's "Blocking waiting for file lock on build
  directory" message. The message about the package cache lock (in $CARGO_HOME, shared by every method)
  appears in every method under concurrency and is not counted.
- The first run after harness setup is slower (diag1 round 0: allocate 893 ms); the discarded warmup absorbs it.
