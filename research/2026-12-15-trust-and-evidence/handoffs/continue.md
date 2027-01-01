Continue vepo work (github.com/perintyler/vepo; checkout /Users/tyler/repos/vepo). Read first: GOAL.md (don't edit), research/2026-12-15-trust-and-evidence/README.md (what happened 15 December, open PRs, measurements, follow-ups), research/2026-12-15-sequence-and-cold-open/next-problems/NEXT-PROBLEMS.md, research/README.md (index of all research), docs/INTERFACE_SPEC.md, docs/BENCHMARKS.md.

Product ambitions, in order (each builds on the previous): (1) best-in-class worktree management — starting, switching, testing, retaining, cleaning up environments; (2) best-in-class everyday development — search, edit, review, rebase, combine, land; (3) intelligent parallel development — understand how independent changes interact, find incompatibilities early, skip unnecessary execution. Work on (1) first. Trust before speed.

Tasks, in order:
1. PRs #47 (tuned-Git harness) and #48 (idle-VM Linux results): if still open, get an independent review of the current head and merge on approval with `CI result` green; rebase whichever lands second (small conflict in scripts/test_git_workflow_bench.py's summaries tuple and docs/BENCHMARKS.md).
2. (Update 2026-12-16: #42–#45 and #53 merged by other sessions; #49, #51, #52 now cover items 4 and 5 below. Check GitHub before starting any of these, and don't duplicate them.)
3. Cold Slot when the host index lacks stat data (re-measure first: #53 changed index_stat_sync hashing) (fresh clone / `git read-tree`): 13.6 s create + 9.6 s first `git status` on the kernel vs 1.6 s + 0.23 s normally. crates/vepo-project/src/index_stat_sync.rs. Reproduction scripts: research/2026-12-15-trust-and-evidence/kernel-cold-slot/ (the "nohostidx" case).
4. #34 follow-ups: allow Slot release when staged blobs equal working files; reclaim pools of deleted repositories; clear user-created intent-to-add entries; one-off `vepo run` Slots stuck dirty.
5. `.venv`/`venv` symlinked to the host in Slots.

Process (the owner's rules):
- Every PR: independent blind review subagent started when the PR opens, in parallel with CI; read-only; ends with a VERDICT line. Merge only at the reviewed head (`--match-head-commit`) with `CI result` passing. No merge queue (user-owned repo); merge non-overlapping PRs back to back.
- Builds, heavy tests and all timings on the rented Mac (`ssh -F /Users/tyler/repos/vepo/research/rentamac/ssh_config rmac`, under ~/work/<yours>.noindex), not the laptop. Shared machine: don't touch others' folders/processes; record load with any timing; don't time while another benchmark runs. Rental ends ~22 December.
- Fixes need tests plus a quick sanity timing; careful measurement only for proof runs.
- No Co-authored-by trailers. Never run vepo against /Users/tyler/repos/vepo itself; never `vepo gc --all`. Laptop cargo only via `flock /tmp/vepo-cargo.lock env CARGO_BUILD_JOBS=3 cargo ...`.
- Record results in research/<date>-<topic>/ (git-ignored) and link from research/README.md. Keep the owner updated in short plain summaries.
