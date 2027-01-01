Run vepo's macOS proof-tier benchmarks on the rented Mac, unattended, and open one PR with the data. Don't merge.

Prerequisite: PR #47 is merged (f3ac4b8). First fix its known gap (PR #47's last comment): `fsmonitor_trace_problem` in scripts/git_workflow_bench.py accepts Git's `builtin:fake` token, written when the fsmonitor daemon fails to answer. Make it fail on `builtin:fake` and on `fsmonitor_ipc__send_query`, accept only the query/refresh token, add a test, open a small PR, get an independent blind review and merge on approval with `CI result` green. Then run.

Why: every published macOS number came from a busy laptop (start load 4–42 on 10 cores) and none meets GOAL.md's proof rules (read GOAL.md; don't edit it). See research/2026-12-15-trust-and-evidence/README.md and docs/BENCHMARKS.md.

Machine: `ssh -F /Users/tyler/repos/vepo/research/rentamac/ssh_config rmac` — Apple M-series, 12 cores, cargo and git installed, no brew/node/pnpm/jj (install user-locally under ~/work/proof). Shared with other sessions: never touch other ~/work folders or their processes. Work under ~/work/proof and ~/work/proof.noindex; every worktree, Slot pool and fixture for every tool goes under a `.noindex` folder.

Quiet rule: before each scenario group, check `uptime` and the top CPU processes; if another benchmark, build or test is running or load > ~1.5, wait (re-check every 5 min). The harness's guard (scripts/bench_guard.py) must be active so a noisy run is refused. If it never goes quiet for 2 hours, stop and report.

Setup: clone origin/main to ~/work/proof/vepo, `cargo build --release`, confirm `vepo --version` shows the SHA and `clean`. Install competitors: Worktrunk, jj, clove; record versions. Git's builtin fsmonitor daemon is used for tuned Git on macOS (no Watchman needed); the harness verifies it answers before each timed command.

Run (see docs/BENCHMARKS.md for exact flags):
- `python3 scripts/git_workflow_bench.py --vepo <release vepo> --repos vue,linux --tier proof --out <dir>` for the default scenarios, and again with `--scenarios everyday`.
- scripts/agent_e2e_bench.py and the lockfile scenario if they support macOS.
Render with `scripts/render_bench.py ... --summary summary.md --full results.md` WITHOUT `--draft`. If it refuses, fix the cause (noise, dirty build, unverified fsmonitor, missing tuned rows); never bypass.

Output: raw JSON and summaries under docs/benchmarks/<date>-macos-proof/ on a branch off origin/main; a PR with machine, load figures, vepo SHA, Git and competitor versions, fixture commits, and a wins/ties/losses table against tuned Git. Don't edit README.md, the BENCHMARKS.md verdicts or GOAL.md — list where the new numbers disagree with what's published. No co-author trailers. Never run vepo against /Users/tyler/repos/vepo. Write a short STATUS.md in research/2026-12-1x-macos-proof/.

Report: PR number, proof table, anything refused or skipped and why, total wall time.
