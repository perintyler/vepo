# Best-in-class targets for everyday Git development

Researched 2026-12-14 to extend vepo's benchmark suite beyond the local loop for parallel lines of work. For each area: the best-in-class tool, the strongest published numbers found, what a fair head-to-head benchmark should measure, and a suggested fixture. Numbers are the publishers' own, on their hardware. Items marked **[unverified]** could not be confirmed from a primary source. [GOAL.md](../GOAL.md#coverage) summarizes this into the Coverage table.

## 1. Everyday commands at scale

**Best in class:** for `git status`, Git with the built-in fsmonitor, the untracked cache and a sparse index, which `scalar register` sets up. For `git log -- <path>`, a commit-graph with changed-path Bloom filters. Sapling uses Watchman for `sl status` and Segmented Changelog for log and blame.

**Published numbers:**
- Chromium (~393K files, Windows, 4 cores): `git status` 17.6 s → 0.83 s with fsmonitor and the untracked cache; a synthetic 2M-file repo 85.1 s → 0.75 s. The first run after enabling took 19.8 s while the daemon synced. [GitHub, Jun 2022](https://github.blog/2022-06-29-improve-git-monorepo-performance-with-a-file-system-monitor/)
- Sparse index: a 2M+ file repo with ~100K files populated, `git status` 1.3 s → under 200 ms, index 180 MB → under 10 MB. [GitHub, Nov 2021](https://github.blog/2021-11-10-make-your-monorepo-feel-small-with-gits-sparse-index/)
- Office (~700K of 3M files populated): `git status` 12.2 s without fsmonitor, 1.5 s with it. [Microsoft, Feb 2020](https://devblogs.microsoft.com/devops/introducing-scalar)
- Windows before GVFS: status ~10 min, checkout up to 3 h, commit 30 min; with GVFS, status 4–5 s. [Microsoft, Feb 2017](https://devblogs.microsoft.com/devops/announcing-gvfs-git-virtual-file-system/)
- Changed-path Bloom filters: `git log -- path` 2–5× faster on the git and Linux repos. Seen only in a mailing-list reply quoting the cover letter. [lore.kernel.org, 2020](https://lore.kernel.org/git/86o8trdeyh.fsf@gmail.com/) **[unverified tables]**
- Sapling: `sl log FILE` under a second regardless of file age; no status or checkout timings published. [Meta, Nov 2022](https://engineering.fb.com/2022/11/15/open-source/sapling-source-control-scalable/)
- jj: no official comparison found. Informal hyperfine runs show `jj status` ~0.7–1.0 s on a Linux checkout with Watchman. jj ships `jj bench` and Criterion benchmarks. **[unverified]**

**Fair head-to-head:** compare against tuned Git (Scalar, or fsmonitor + untracked cache, commit-graph with `--changed-paths`, sparse index where it applies), not defaults. Report each command cold (daemon just started), warm with a clean tree, and warm with N dirty files.

**Fixture:** Chromium, or the Linux kernel copied 4× (~350K files). `status` clean and after touching 100 files, `diff`, `log -- drivers/gpu/drm/i915`, `blame MAINTAINERS`, `add` + `commit` of 10 files.

## 2. History work

**Best in class:** merge-ort (Git's default since 2.34); in-memory rebases with `git replay` (experimental, no interactive mode), git-branchless `move`/`restack`, git-revise; jj's automatic descendant rebase; Sapling `restack`.

**Published numbers:**
- GitHub's switch from libgit2 to merge-ort: P50 merge 71 ms → 7.7 ms, P99 1.63 s → 330 ms; over 730K+ rebases, total time 2.56 h → under 10 min. [GitHub, Jul 2023](https://github.blog/2023-07-27-scaling-merge-ort-across-github)
- git-branchless: rebasing 20 commits on gecko-dev ~10 s with `git rebase`, ~1 s with `git move`; the author calls the timings unscientific. "Lightning-fast rebases with git-move", Oct 2021, linked from [git-branchless](https://github.com/arxanas/git-branchless). **[found only on a mirror]**
- git-revise: a one-line fixup 11 commits deep, 16.9 s with `rebase -i --autosquash`, 0.54 s with `git revise`; described as old and unscientific. [git-revise docs](https://git-revise.readthedocs.io/en/stable/performance.html)
- jj and Sapling restack: no published numbers.

**Fair head-to-head:** rebase a stack of K = 1, 10, 50 commits onto a `main` that moved by M commits, with no conflict and with one; count working-tree files written (mtime changes trigger watchers and rebuilds); the cost of a fixup deep in a stack; bisect steps per second.

**Fixture:** a 20-commit stack on vuejs/core from an older tag, rebased onto `main`; `git bisect run` on the Linux kernel between two tags with a cheap predicate.

## 3. Conflict resolution

**Best in class:** Mergiraf (any language), Spork (Java); research tools LastMerge, jDime, IntelliMerge and LLM resolvers; jj stores conflicts as first-class objects, so rebases never stop partway.

**Published results and datasets:**
- LastMerge vs Mergiraf vs Spork vs jDime: Mergiraf has 42% fewer false negatives than Spork; generic tools ran about as fast as language-specific ones. A claim that Mergiraf has about twice Spork's false positives (290 vs 150) came from a search snippet **[unverified]**. [arXiv 2507.19687, Jul 2025](https://arxiv.org/abs/2507.19687)
- Merge-Bench: 7,938 real conflict hunks from 1,439 repos in 11 languages, ground truth the developer's resolution; the best LLMs resolve under 60%. [Merge-Bench, 2026](https://homes.cs.washington.edu/~mernst/pubs/merge-bench-icpr2026.pdf)
- "Evaluation of Version Control Merge Tools" (ASE 2024) scores tools by running tests and weights the cost of a wrong merge against an unhandled one. [arXiv 2410.09934](https://arxiv.org/abs/2410.09934)
- ConflictBench: 180 Java merge scenarios, 136 true conflicts. [ASE 2024](https://conf.researchr.org/details/ase-2024/ase-2024-journal-first-papers/22/ConflictBench-A-Benchmark-to-Evaluate-Software-Merge-Tools)
- ConGra: 44,948 conflicts from 34 projects in C, C++, Java and Python. [arXiv 2409.14121, Sep 2024](https://arxiv.org/abs/2409.14121)

**Fair head-to-head:** replay historical merges and classify each result as clean and correct (matches the developer's resolution, or the tests pass), clean but wrong, or conflicted, plus time per merge. Score by tests rather than conflict counts, which reward tools that merge silently and wrongly.

**Fixture:** a Merge-Bench subset filtered to TypeScript/JavaScript, Python and Rust; merges mined from vuejs/core and requests.

## 4. Stacked branches and review

**Best in class:** Graphite (`gt restack`/`submit`), Sapling + ReviewStack, ghstack, spr, GitButler virtual branches, git-town. **No published performance numbers found for any of them.**

**Fair head-to-head:** the local cost of syncing a stack of K pull requests after `main` moves (restack, then prepare only the changed commits to push, network excluded); amending a middle commit, splitting a commit, reordering.

**Fixture:** a 10-commit stack on vuejs/core; amend commit 3 and time until every descendant is ready to push.

## 5. Huge repositories and fresh workspaces

**Best in class:** EdenFS + Sapling (Meta), Google Piper/CitC (internal), VFS for Git (maintenance only) → Scalar, Git partial clone with cone-mode sparse checkout.

**Published numbers:**
- GVFS on Windows: clone 12 h+ → a few minutes, checkout 2–3 h → 30 s, status 10 min → 4–5 s. [Microsoft, Feb 2017](https://devblogs.microsoft.com/devops/announcing-gvfs-git-virtual-file-system/)
- Clone study: on torvalds/linux, shallow clone 4× faster than full, treeless 2×, blobless 1.5×; apple/swift 50 s full, 8 s shallow, 16 s treeless, 22 s blobless. [GitHub, Dec 2020](https://github.blog/2020-12-22-git-clone-a-data-driven-study-on-cloning-behaviors/)
- Google, January 2015 snapshot: 86 TB, ~2B lines, 9M source files. [Potvin & Levenberg, CACM, Jul 2016](https://cacm.acm.org/magazines/2016/7/204032)
- Meta: "tens of millions of files, commits, branches" (Sapling post above).

**Fair head-to-head:** time to first build in a fresh workspace (clone or fetch, checkout, first build), later fetches, and bytes transferred.

**Fixture:** the Linux kernel over a local `git daemon`: full clone, `--filter=blob:none` with cone sparse on `drivers/net`, `--filter=tree:0`, and vepo.

## 6. Build caches across parallel directories

**Best in class:** Bazel/Buck2 remote execution and cache (content-addressed, independent of checkout path), sccache and ccache, Turborepo/Nx caches, a shared `CARGO_TARGET_DIR` (serializes on cargo's lock; absolute paths can defeat caching **[unverified]**).

**Published numbers:** none verified. Buck2's launch claim "builds 2x as fast as Buck1" **[unverified, from memory]**.

**How worktree tools handle it:** Worktrunk copies gitignored caches (`target/`, `node_modules/`) into a new worktree with `wt step copy-ignored`, controlled by `.worktreeinclude`, using copy-on-write where available. [Worktrunk docs](https://docs.rs/crate/worktrunk/latest/source/docs/static/extending.md). clove, Grove, rift, gtr and wtp not verified.

**Fair head-to-head:** time to a passing test in a new directory with a cold directory, a copy-on-write cache copy, a shared target directory and sccache; wall time and disk.

**Fixture:** requests (`pytest`, warm venv), vuejs/core (`pnpm install` + `vitest run`), and a Rust repository such as ripgrep (`cargo test`).

## 7. Benchmark suites and methods to adopt

- Git's `t/perf` (`GIT_PERF_REPO`, `GIT_PERF_LARGE_REPO`, `./run`, `aggregate.perl`); p2000 (sparse index) and p7519 (fsmonitor) could be pointed at vepo through a wrapper.
- hyperfine with `--warmup`, `--prepare` and JSON export, as jj's developers use.
- `jj bench` and jj's Criterion benchmarks for revset and log performance.
- Test-based scoring from the ASE 2024 merge-tool paper for anything involving conflicts.
- Multi-agent work: CAID (Geng & Neubig, [arXiv 2603.21489](https://arxiv.org/abs/2603.21489), 2026) coordinates agents through worktree, commit and merge, reporting +25.6 points on PaperBench and +14.7 on Commit0 over a single agent **[unverified]**. No SWE-bench-style benchmark measuring version-control overhead itself was found.

## 8. Editors and language servers

- rust-analyzer: one anecdote, a fresh worktree of a 431-file workspace took 66.97 s for the first workspace symbol search and 0.10 s warm; each copy of a checkout added ~520 MB of memory. [Hackernoon, Nov 2026](https://hackernoon.com/i-built-a-rust-language-server-that-uses-a-fraction-of-rust-analyzers-memory) **[unverified]**
- tsserver and JetBrains: no per-worktree numbers found. JetBrains documents shared indexes and worktree support ([docs](https://www.jetbrains.com/help/rust/use-git-worktrees.html)).
- File watchers: fsmonitor's first run after the daemon starts is slower (19.8 s vs 17.9 s on Chromium); each new worktree pays that and adds a watcher.

**Fair head-to-head:** time from opening a new directory until the editor answers (first go-to-definition or `workspace/symbol`), plus peak memory for N directories, driven headless over LSP.

**Fixture:** ripgrep or rust-analyzer with 1, 4 and 8 directories querying `workspace/symbol`; vuejs/core with tsserver.

## Ranked scenarios to add

1. Status, diff and commit against tuned Git on a Chromium-sized tree, cold and warm, clean and dirty.
2. Restacking onto a moving `main`, with and without a conflict, against `git rebase`, `git replay`, git-branchless, jj and Sapling, counting working-tree writes.
3. Merge replay on a Merge-Bench subset plus mined vuejs/core merges, scored by tests.
4. Time to a passing test in a new directory with each build-cache strategy, on requests, vuejs/core and ripgrep.
5. Time until the editor is usable (rust-analyzer and tsserver, 1/4/8 directories), with memory.
6. Fresh clone to first build on the Linux kernel over a local `git daemon`, with bytes transferred.

No published numbers exist for Graphite, ghstack, spr, GitButler, git-town, jj rebases, Sapling restack, ReviewStack, sccache, Turborepo, Nx, or per-worktree tsserver and JetBrains indexing. Measuring any of them would be new public data.
