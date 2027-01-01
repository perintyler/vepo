# Resume: trust fixes and evidence line

2026-12-16 ~00:40 UTC. **Read [../RESUME.md](../RESUME.md) first**: it is the primary resume point for vepo and covers reconciliation (#45, draft #50) and the wider research. This file covers only the trust-fix and benchmark-evidence line. Full record: [README.md](README.md).

## State at pause

- **Merged from this line:** #27, #29–#33, #38, #39, #41, #46, #48 (plus reviews of the other sessions' #34, #36, #40). Main requires the `CI result` check (ruleset on `main`).
- **#47 tuned-Git everyday harness: merged** (`f3ac4b8`) after two review rounds. Known gap, posted on the PR: the fsmonitor trace check accepts Git's `builtin:fake` token (written when the daemon fails to answer). The daemon-status check that runs first catches realistic failures; fix it before the proof run (two lines).
- **Nothing from this line is open.**
- **Taken over by other sessions** (verify on GitHub, don't duplicate):
  - #49: pool cleanup for deleted repositories.
  - #51: `.venv` isolation.
  - #52: release when the staged index matches the working tree.
  - #53 (merged): parallel hashing in `index_stat_sync`. It may affect the fresh-clone cold Slot cost below.
- **Not merged on purpose:** `bench/retained-worktree-sequence` (lazy-Slot Rust, GOAL.md edit).

## What we know

| Claim | Evidence | Trust |
|---|---|---|
| Linux verdicts: start-and-edit on the kernel 8.1 vs 127.5 ms; parallel agents 1.35×; cold kernel directories lose 8–20× to sparse | Idle 2-vCPU VM, kernel and e2e runs at start load 0.05–0.06 (`docs/benchmarks/2026-12-14-cloud-linux`) | Exploratory but sound |
| Every published macOS figure | Busy laptop, start load 4–42 | Rough indication only; re-measure |
| Kernel cold Slot on macOS: 1.6 s create, 0.23 s first `git status` (full worktree 5.4 s / 0.42 s; sparse 0.14 s / 0.06 s) | Rented Mac, load 3–10, [kernel-cold-slot/](kernel-cold-slot/) | Exploratory; the old ~12 s problem is gone in the normal case |
| Same, but host index without stat data (fresh clone): 13.6 s + 9.6 s | Same | Exploratory; re-measure after #53 |
| Reused writable Slot reopen 4.1 s → 0.1 s (#39) | Rented Mac, load 3–7 | Exploratory; the 40× gap is far beyond noise |
| No published number meets GOAL.md's proof rules | — | — |

## Next steps for this line

1. Fix the `builtin:fake` gap in `fsmonitor_trace_problem` (see the #47 comment), reviewed, before any proof run.
2. Run the macOS proof run: paste [handoffs/macos-proof-run.md](handoffs/macos-proof-run.md) into a new session. The rented Mac expires about 22 December; how to use it: [../rentamac/README.md](../rentamac/README.md).
3. Re-measure the fresh-clone cold Slot after #53 with the `nohostidx` case in [kernel-cold-slot/](kernel-cold-slot/). Fix it if it's still slow.
4. Owner decision: GOAL.md's Status section still says "Linux beats or matches on opening" and "losses are 0.3–2 ms"; both are contradicted.

Working rules: [handoffs/continue.md](handoffs/continue.md) (the blind review before every merge, timings on the rented Mac only, no co-author trailers).
