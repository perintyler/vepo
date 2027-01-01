# Benchmark infrastructure handoff · 15 December 2026

For the session that will dispatch an implementation agent to improve vepo's benchmark harnesses. It is self-contained. Read it, settle the open questions at the end, then give the agent the brief in the fenced block. Code references are to `main` at `fd30431` unless a branch is named; statements I could not check are marked.

## What vepo is, the goal, and the two problems

vepo separates code changes from execution directories. A **Delta** is an immutable set of edits over a Git base commit. A **Slot** is a real directory with a lease daemon, materialized when a stock tool has to run.

The goal, from `GOAL.md`: be the most performant way to edit code and use Git, proven head to head against tuned Git, jj and Worktrunk, with losses published. The proof comes from scripts in `scripts/`: `git_workflow_bench.py` (the published tables), `agent_e2e_bench.py`, and `render_bench.py` (turns result files into the Markdown in `docs/`).

1. **Benchmarks are expensive and disruptive.** The developer's 16 GB Mac is saturated when they run, and several agent sessions start them at once.
2. **They measure too little.** This week several headline results were withdrawn or corrected after fairer reruns. In each case the harness had no field that would have shown the problem.

## What exists

**`main` (`fd30431`).** History was rewritten and the GitHub repository recreated on 15 December. `main` is `da5f17b` plus 12 commits. Pull requests now number 1 to 3; any older number (the original plan cites "pull request 16") refers to nothing. None of the 12 newer commits touches `scripts/` or `.github/`.

**`origin/bench/lock-and-load`** (tip `8c3d319`, three commits, based on `da5f17b`, so 12 behind `main`). Contains step 1 of the plan below:

- `scripts/bench_guard.py` (394 lines): an exclusive `flock` on `~/.cache/vepo-bench/lock`, wait or refuse (`VEPO_BENCH_LOCK=refuse`, exit 75); a record of load average, swap and free disk at start and end, embedded as `meta.load` and appended to `~/.cache/vepo-bench/runs.jsonl`; a `noisy` flag when 1-minute load exceeds half the cores at start.
- `scripts/test_bench_guard.py` (14 tests) and a CI step that runs it.
- Twelve harnesses wrapped in `bench_guard.main(...)`; `render_bench.py` exits 2 on noisy results unless `--draft`.
- The files it changes do not overlap with the 12 newer commits on `main`, so its commits should apply to `main` cleanly. Inferred from file lists; I did not apply them.

**`origin/bench/tiers`** (tip `140b2c5`, based on `da5f17b`). Contains step 2, stacked on lock-and-load:

- `--tier explore|compare|proof`, `--tools`, `--baselines`; a `BaselineStore` under `~/.cache/vepo-bench/baselines` keyed by tool versions, fixture commit, scenario, machine and a hash of the harness file; a `git worktree add` anchor with a 10% drift limit; `render_bench.py` refuses non-proof tiers; `scripts/test_bench_tiers.py`; a CI step that also runs `test_git_workflow_bench.py`.
- **Stale in one respect:** it merged lock-and-load at `a3fe554`, before that branch's last commit `8c3d319` (which replaced `pgrep -f` with `ps` plus Python's `re` because the macOS CI job failed). Its copy of `bench_guard.py` is the older one.
- It rewrites about 1,000 lines of `git_workflow_bench.py`, mostly inside the scenario functions (tool filtering). `run_cases` and `summarize` look unchanged apart from their position.

**`origin/claude/dev-bottlenecks` does not exist.** It is not on the remote, not a local branch, and no ref in the repository carries a workflow file other than `ci.yml`. If a nightly benchmark workflow was written, it did not survive the repository recreation. Step 5 starts from nothing.

**`feat/trace-replay`** is open as pull request 2. It adds the opt-in `VEPO_TRACE_LOG` recorder (`crates/vepo-core/src/trace.rs`) and `scripts/replay_trace.py`. It is a later dependency for metric 9, not work for this agent.

**What `main` does not do today** (checked in `scripts/git_workflow_bench.py` and `.github/workflows/ci.yml`):

- No CI step runs `scripts/test_git_workflow_bench.py`. Only the tiers branch adds one.
- `run_cases` walks the tools in the same fixed order on every iteration.
- `tool_versions` records the first line of `vepo --version`. There is no binary hash and no source revision.
- `render_bench.py` calls anything within 5% a tie, a fixed band with no measured basis.
- A search of the file for `fsmonitor`, `untrackedCache` and `scalar` finds nothing, although `GOAL.md` requires tuned baselines. Its Git configuration is a neutral one (`Env.__init__`).

## What the suite records today

From `Case`, `run_cases`, `summarize`, `machine` and `main` in `scripts/git_workflow_bench.py`:

| Recorded | Field | How |
|---|---|---|
| Wall time per case | `median_ms`, `p25_ms`, `p75_ms`, `min_ms`, `n` | `time.perf_counter` around each step's subprocess; quartiles from `statistics.quantiles` |
| Per-step breakdown | `breakdown_median_ms` | median per step label |
| Failures | `failures` | list of strings; a case is dropped after two |
| First-use costs | `first_use` | only where a scenario supplies them |
| Disk | `disk_growth_mb_median` | change in `shutil.disk_usage(work).used`, the whole volume |
| Load | `meta.machine.loadavg_start`, `meta.loadavg_end` | `os.getloadavg()` |

Verification runs after every iteration, untimed, and its result is pass or fail. `agent_e2e_bench.py` adds peak resident memory (a 0.1 s `ps` sampler over the harness's descendants plus lease daemons whose command line contains the work directory) and `agent_p95`, a 95th percentile over agents within one run.

Not recorded anywhere: CPU time, memory in the main suite, maximum or 95th percentile, tool order, binary identity, filesystem, cache state, or anything after a command returns.

## The work, in the order I propose

> **Decision on commit order (15 December): lock, then tiers, then metrics.** The sections below are lettered a (lock), b (metrics), c (tiers); do them in the order a, c, b. The tiers change rewrites about 1,000 lines of `git_workflow_bench.py`, so adding metrics first would mean carrying them through that rewrite. Scope and acceptance criteria are unchanged. The metrics must cover every tier.

This order is a proposal. The reasoning: (a) is nearly done and protects the Mac at once; (b) is cheap and would have changed this week's conclusions, so it comes before anything that only reduces cost; (c) through (g) follow the original plan. The main cost of this order is that (c)'s commit must be applied over (b)'s edits to the same file. If you would rather avoid that, swap (b) and (c). (b) should then confine itself to `run_steps`, `run_cases`, `summarize`, the `meta` block and the renderer, which the tiers branch barely touches.

| Step | What | Depends on |
|---|---|---|
| a | Bring over the lock and load record | Nothing |
| b | Metrics 1-4 and 8 in `git_workflow_bench.py` and its result schema | a |
| c | Tiers, with the compare-tier requirement | a, b |
| d | Scratch volume, attributable disk, metrics 5-7 | c |
| e | CI regression check with a noise floor and a large-repository case | c |
| f | Scheduled proof runs | c, d |
| g | Docs | all |

**Delivery.** Steps (a) to (c) go to the implementation agent now and arrive as one pull request against `main`, one commit per step, for the user and the coordinator to review. The agent merges nothing. Steps (d) to (g) are follow-ups that need the user's go-ahead after that review; the agent must not start them.

**Bringing the old branches over.** `lock-and-load` and `tiers` were written as a stack and both contain merge commits, so they are sources of content, not branches to publish. On one new branch off current `main`, cherry-pick the non-merge commits (`68ccade` and `8c3d319` for step a; `2c60357` for step c) or re-apply their diffs, and squash to one commit per step. No pull request is opened from either old branch, and neither is pushed to or deleted.

### a. Lock and load record

Bring the content of `origin/bench/lock-and-load` onto the new branch as the first commit.

Done when: `python3 scripts/test_bench_guard.py` passes on macOS and Linux CI; a second harness started while one runs waits, or exits 75 with `VEPO_BENCH_LOCK=refuse`; `render_bench.py` exits 2 on a result whose `meta.load.noisy` is true; the result files already under `docs/benchmarks/` still render.

### b. Metrics that would have changed this week's conclusions

Add these to every case in `git_workflow_bench.py`. Numbering follows the full list in the next section.

1. **Work after the command returns.** Total CPU time (user plus system) over the whole process tree, including daemons the tool leaves running, and time until that tree is quiet. Children the harness waits for are reported by the operating system (`resource.getrusage(RUSAGE_CHILDREN)` or `os.wait4`). Detached daemons are not, so they need a process sampler; the one in `agent_e2e_bench.py` is the starting point and should move to a shared module.
2. **Memory.** Peak resident memory during the case and idle resident memory once quiet, summed over everything the tool leaves running, including Git's fsmonitor daemon or Watchman for the Git rows.
3. **Worst case.** `max_ms` and `p95_ms` beside the quartiles. With fewer than 20 samples the 95th percentile is the maximum; say so in the output and do not interpolate.
4. **Noise floor.** In every scenario, one tool (the plain Git baseline) runs twice as two separate cases in the same interleaved loop. The spread between the twins is stored per scenario and printed beside every comparison. `render_bench.py` uses it in place of the fixed 5% band: a difference smaller than the floor is a tie.
8. **Run conditions.** Tool order within each round, rotated between rounds and recorded; SHA-256 of the vepo binary and the source revision it was built from (not the harness repository's revision); the filesystem type of the work directory and of each tool's build-output and cache directories; cache state per case (warm, cold daemon, cold page cache).

Done when: a result file for an existing scenario (`start-edit` on `requests`) contains, per row, `cpu_ms`, `quiet_ms`, `peak_rss_mb`, `idle_rss_mb`, `max_ms` and `p95_ms`, and in `meta` the tool order per round, the binary hash and revision, and filesystem types; the twin control's spread is printed next to each comparison in `results.md` and in `render_bench.py` output; order rotation is covered by a test; older result files without these fields still render; tests sit in `scripts/test_git_workflow_bench.py` and CI runs that file.

### c. Tiers

Apply the tiers commit (`2c60357`) on top of (a) and (b) as the third commit, keeping `bench_guard.py` as step (a) left it.

**Requirement: the compare tier is for orientation only.** It sets fresh vepo timings against stored competitor timings, which is a cross-run comparison. That is what produced false results this week: the same cloud machine ran about 6% slower after a reboot, and one withdrawn "win" was 4%. A 10% anchor would have caught neither. Keep the tier, and make every compare-tier output (terminal, `results.md`, `results.json`) state that differences under about 15% are not meaningful. It must never feed a published table.

Done when: `render_bench.py` refuses explore-tier, compare-tier and noisy results without `--draft` (a test exists on the branch: `test_5_only_proof_results_render_for_docs`); the 15% statement appears in compare output and is tested; stored rows are marked as stored.

### d. Cheaper iterations, attributable disk, metrics 5-7

From the original plan: work directories on a scratch volume that is deleted whole, and an adaptive iteration count between 3 and 7.

- **Requirement: verify on every iteration wherever state carries between iterations.** The original plan verified only the first iteration outside the proof tier. This week's defects appeared on later iterations: build output left over and reused across rounds, and stale directory content after a Slot was retargeted. Verification is cheap next to a build.
- **Requirement: use the scratch volume to measure disk.** Used space on a dedicated volume is attributable to the tool. The whole-volume counter gave zero and negative readings repeatedly this week.
- Add metrics 5, 6 and 7.

Done when: disk figures for a known-size operation are positive and repeatable on a dedicated volume; each row has file count, shared against exclusive bytes where the filesystem reports them, and bytes left after cleanup; correctness is a count per row.

### e. CI regression check

From the original plan: on pull requests touching `crates/`, explore-tier runs alternate `main`'s build and the pull request's build and fail if the pull request is more than 10% slower.

- **Requirement: a noise floor.** Run the same build against itself in the same job and show the threshold is above the runner's own variation. If it is not, raise the threshold or the sample count; do not ship a check that fails at random.
- **Requirement: at least one large-repository case.** vepo's value and its regressions are on large trees (lease startup on the Linux kernel, for example), not on small fixtures.

Done when: a same-build run passes repeatedly with its spread printed; a deliberately slowed build fails; the large-repository case runs within the job's time limit or on the dedicated machine.

### f. Scheduled proof runs

From the original plan: a weekly proof-tier run on a cloud Linux machine that opens a results pull request, and a documented, disabled launchd job for macOS.

**Requirement: a dedicated machine of adequate size, not a 2-core box.** The original plan's numbers came from 2 vCPUs and 8 GB, and the ordering artifact under metric 8 arose on that kind of machine. Recommended shape, already used this week: Google Cloud `c3-standard-8-lssd` (8 vCPUs, 32 GB, btrfs on local NVMe), created with a 24-hour maximum run duration and delete-on-termination, no service account, and a startup script that formats the local SSD as btrfs and installs build tools. The startup script and the exact creation command are in `cloud-machine/` next to this file (`startup.sh` and `README.md`).

### g. Docs

`GOAL.md` states that the proof rules apply to published claims only. `docs/BENCHMARKS.md` documents the tiers, the new metrics, and which machine produced each table.

## Metrics the suite should record, with the evidence

1. **Work after the command returns.** vepo moves work off the critical path: a background search-index build (7-13 s of CPU and up to 2.7 GB on the kernel), a detached process that seeds build output, late watcher registration. Stopping the clock at command return flatters that.
2. **Memory, every case and tool.** A kernel lease idled at about 1 GB with search prewarm and 36 MB without. The main suite never showed it.
3. **Worst case.** A tuned sparse Git worktree switched in 38 ms during its first second and 4 ms afterwards, because Git re-checks files written in the same second as its index. Medians of 48 and 81 ms in two runs hid that.
4. **Noise floor.** The same tool against itself in the same run, beside every comparison.
5. **Attributable disk.** Space owned by each tool, shared against exclusive on copy-on-write filesystems, file count, and what remains after cleanup.
6. **Side effects on the next step.** Files rewritten by a switch, and rebuild work triggered. For Cargo: 9 of 33 crates recompiled with warm build output against 33 of 33 cold, which explained the build results better than any timing.
7. **Correctness as a count.** Silent divergences: a fresh Slot whose `git status` is not clean, a search that disagrees with an exhaustive scan.
8. **Run conditions.** vepo's time to record 10 files on Chromium was 3.02 s right after jj's 6.9 s commit and 1.14 s otherwise. A 4% "win" was the Slot's build output on ext4 while Git's was on btrfs. A 28% "win" was build output left from a previous round. One harness printed the harness repository's revision as the tool version.
9. **Cost to an agent.** Tool calls, round trips and output size per task. Depends on pull request 2 (`VEPO_TRACE_LOG`). Not in scope yet.

The figures above come from this week's research record and the user's review. I did not re-measure them.

## Method rules learned this week

- Tune both sides equally. Where vepo shells out to Git, also measure vepo in a tuned repository.
- Pick the best baseline per repository size. Plain Git beats hook-based tuned Git on small repositories.
- Label rows that are not like for like. `vepo status` lists Deltas and does not scan a working tree.
- Keep every method's build output on one filesystem, and clear or deliberately seed leftover state. Per the research record, a Slot's Cargo build output lives under `$HOME/.cache/vepo/cargo-target` and ignores `VEPO_CACHE_DIR`. The harness sets `VEPO_CACHE_DIR` and assumes that isolates a run. `crates/vepo-core/src/config.rs` confirms the location; I did not verify that the variable is ignored.
- Let file timestamps settle before timing Git.
- Compare within a run only.

## Rules for the agent

- Work in `/Users/tyler/repos/vepo` on a single branch off current `main`. One well-described commit per step, so the review can follow them.
- Push that branch and open exactly one pull request against `main`. Do not merge it, do not enable auto-merge, do not push to `main`, and do not open a stack of pull requests. Opening the pull request is the end of the task: stop and report.
- The pull request description must make review easy: what changed per commit; each acceptance criterion and how it was checked; a before and after example of a result file showing the new fields; what was run and on which machine; anything not done; the open questions for the user.
- Scope is steps (a) to (c). Do not start (d) to (g).
- Never run more than a smoke-sized benchmark on the Mac: one small fixture, one scenario, one iteration. Prefer the mocked unit tests.
- Do not touch untracked files under `docs/` or anything under `research/`.
- Other agents are editing `crates/` and the lease code. Stay in `scripts/`, `.github/` and `docs/`.
- Every harness change needs a test beside the existing ones (`scripts/test_git_workflow_bench.py`).
- Keep existing result files (`docs/benchmarks/2026-12-12/`, `2026-12-14-*`) readable by the renderer, or migrate them.
- Do not create, stop or delete cloud machines.

## Brief: steps a to c

```text
DECISION ON ORDER: make the commits in this order: (1) lock and load record,
(2) tiers, (3) metrics. The steps below are lettered a (lock), b (metrics),
c (tiers); do a, then c, then b. The tiers change rewrites about 1,000 lines
of git_workflow_bench.py, so the metrics go in after it and must work in
every tier. Scope and acceptance criteria are unchanged.

Improve the benchmark harnesses of the vepo project. Work in
/Users/tyler/repos/vepo, on ONE new branch off current main (fd30431 or
later).

Delivery. Do steps a, b and c below on that single branch, as three
well-described commits, one per step, so a reviewer can follow them. Then
push the branch and open exactly one pull request against main. Do not
merge it, do not enable auto-merge, do not push to main, and do not open
more than one pull request. Opening the pull request is the end of the
task: stop and report. The user and a coordinator will review it. Do not
start the follow-ups listed at the end; they need the user's go-ahead
after the review.

The pull request description must contain: what changed, per commit; each
"Done when" criterion below and how you checked it; a before and after
example of a results.json row and meta block showing the new fields; what
you ran and on which machine; anything you did not do; and these open
questions for the user: should the default tier stay proof or become
explore; where should the weekly proof run live (a scheduled cloud
machine or GitHub Actions); should macOS proof runs wait for a quiet
machine.

Limits. This Mac has 16 GB and is shared with other agent sessions. Never
run more than a smoke-sized benchmark on it: one small fixture (requests),
one scenario, one iteration. Prefer the mocked unit tests. Do not create,
stop or delete cloud machines. Stay in scripts/, .github/ and docs/: other
agents are editing crates/ and the lease code. Do not touch untracked files
under docs/ or anything under research/. Every harness change needs a test
in or beside scripts/test_git_workflow_bench.py. Result files already under
docs/benchmarks/ must still render with scripts/render_bench.py, or be
migrated in the same pull request.

Background. vepo separates code changes (Deltas: immutable edit sets over a
Git base) from execution directories (Slots: real directories with a lease
daemon). Its goal (GOAL.md) is to be the fastest way to edit code and use
Git, proven head to head against tuned Git, jj and Worktrunk, with losses
published. The published tables come from scripts/git_workflow_bench.py,
rendered by scripts/render_bench.py. Two problems: benchmark runs saturate
the machine and several sessions start them at once; and the suite records
only wall time (median, quartiles, minimum), a per-step breakdown, a
failure list, whole-volume disk growth and load average, so several results
were withdrawn this week for causes it could not show.

The repository's history was rewritten on 15 December 2026. Both branches
below are based on da5f17b, 12 commits behind main. None of those 12
commits touches scripts/ or .github/. Old pull request numbers are dead.

The two branches were written as a stack and contain merge commits. Use
them as sources only: cherry-pick their non-merge commits onto your branch
(68ccade and 8c3d319 for step a; 2c60357 for step c), or re-apply their
diffs, and squash to one commit per step. Do not open pull requests from
the old branches, and do not push to or delete them.

Step a (first commit): the lock and load record.
origin/bench/lock-and-load (tip 8c3d319) adds scripts/bench_guard.py (one
benchmark per machine through a flock on ~/.cache/vepo-bench/lock; load,
swap and free disk recorded as meta.load; a noisy flag), its tests, a CI
step, wraps twelve harnesses, and makes render_bench.py refuse noisy
results unless --draft. Bring it onto your branch, read it and run its
tests.
Done when: scripts/test_bench_guard.py passes; a second harness waits, or
exits 75 with VEPO_BENCH_LOCK=refuse; render_bench.py exits 2 on a noisy
result; existing files under docs/benchmarks/ still render.

Step b (second commit): record what the suite misses. In
scripts/git_workflow_bench.py,
for every case (see Case, run_steps, run_cases, summarize, tool_versions,
machine, main), add:
1. Work after the command returns: total CPU time (user plus system) over
   the tool's whole process tree including daemons it leaves running, and
   time until that tree is quiet. Waited-for children are covered by
   resource.getrusage(RUSAGE_CHILDREN) or os.wait4. Detached daemons are
   not; sample them. scripts/agent_e2e_bench.py has a ps-based sampler that
   finds descendants and lease daemons by work directory; move it to a
   shared module and extend it to CPU time. Reason: vepo defers a search
   index build (7-13 s of CPU, up to 2.7 GB on the Linux kernel) and other
   work past command return.
2. Memory: peak resident memory during the case and idle resident memory
   once quiet, for everything the tool leaves running, including Git's
   fsmonitor daemon or Watchman. Reason: a kernel lease idled at about
   1 GB and the suite never showed it.
3. Worst case: max_ms and p95_ms beside the quartiles. With fewer than 20
   samples p95 equals the maximum; print that, do not interpolate. Reason:
   a Git worktree switched in 38 ms in its first second and 4 ms after,
   and medians hid it.
4. Noise floor: in every scenario run the plain Git baseline twice, as
   two cases in the same interleaved loop. Store the spread between the
   twins and print it beside every comparison, in results.md and in
   render_bench.py, which today calls anything within a fixed 5% a tie.
   A difference smaller than the measured floor is a tie.
5. Run conditions: rotate the tool order between rounds (run_cases uses
   one fixed order today) and record the order of each round; record the
   SHA-256 of the vepo binary and the source revision it was built from
   (tool_versions records only `vepo --version`; do not substitute the
   harness repository's revision); the filesystem type of the work
   directory and of each tool's build-output and cache directories; and
   the cache state of each case (warm, cold daemon, cold page cache).
   Reason: one result changed from 1.14 s to 3.02 s depending on which
   tool ran just before; a 4% "win" was two filesystems.
Keep the change inside the timing functions, the meta block and the
renderer, so that step c applies cleanly. Add a CI step that runs
scripts/test_git_workflow_bench.py; main has none.
Done when: a results.json for scenario start-edit on fixture requests has
cpu_ms, quiet_ms, peak_rss_mb, idle_rss_mb, max_ms and p95_ms per row, and
tool order per round, binary hash, revision and filesystem types in meta;
the twin spread is printed beside each comparison; a test covers order
rotation; result files without the new fields still render.

Step c (third commit): tiers. origin/bench/tiers (tip 140b2c5) adds --tier
explore|compare|proof, --tools, a store of competitor results under
~/.cache/vepo-bench/baselines, a `git worktree add` anchor with a 10%
drift limit, scripts/test_bench_tiers.py, and a renderer that refuses
non-proof tiers. It contains an older bench_guard.py than step a (it
predates commit 8c3d319); keep step a's version. Apply its commit 2c60357
on top of steps a and b.
Requirement: the compare tier sets fresh vepo timings against stored
competitor timings. That is a cross-run comparison and produced false
results this week: one machine ran about 6% slower after a reboot, and a
withdrawn "win" was 4%. The 10% anchor would have caught neither. Keep the
tier for orientation, but every compare-tier output (terminal, results.md,
results.json) must state that differences under about 15% are not
meaningful, and compare-tier results must never feed a published table.
Do not reduce verification: it stays on every iteration in every tier.
Done when: render_bench.py refuses explore-tier, compare-tier and noisy
results without --draft, with tests; the 15% statement is present and
tested; stored rows are marked as stored; all three test files pass in CI.

Follow-ups, not for this task and not to be started without the user's
go-ahead after the review: (d) work directories on a scratch volume,
adaptive iteration count, disk measured as that volume's used space, file
counts, rebuild work triggered, correctness as a count; (e) a CI
regression check with a same-build noise floor and a large-repository
case; (f) weekly proof runs on a dedicated 8-vCPU machine; (g) GOAL.md and
docs/BENCHMARKS.md.

Report: the pull request link, then per step what you changed by file,
what you verified by running and what you inferred from reading, anything
in this brief the code contradicted, and anything you chose not to do.
```

## Open questions for the user

- Should the default tier stay `proof`, as on the tiers branch, or become `explore`? `proof` is the safe default for published numbers; `explore` is the safe default for the Mac.
- Where does the weekly run live: a scheduled cloud machine, or GitHub Actions starting one? Hosted runners are too small and too variable to produce proof numbers themselves.
- Do macOS proof runs wait for a quiet machine, or are they run by hand?
- Is the order above right, or should the tiers commit (c) come before the metrics (b) so it applies to the file it was written against?
