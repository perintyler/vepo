# Vepo research directions · 14 December 2026

**Decision.** Run two small experiments first. On Linux, test whether a fully native `lib/` inside an otherwise lazy tree is worth the setup. On both hosts, try compiling identical inputs once across a batch of Deltas. Only the first experiment can establish a win for a general directory. The second targets time until agents have verified results.

These are proposals from a review of [the research archive](vepo-research-2026-12-14/START-HERE.md) at `7a63a7d`. No prototype performance is claimed here. Source paths below refer to that copy.

## How much work has to disappear?

I recalculated each recorded lazy trial with selected phases subtracted **before** taking the median. All values are milliseconds. Lower is faster.

| Kernel workload | Mac APFS | Linux VM btrfs |
|---|---:|---:|
| New sparse worktree, entire lifecycle | 2,274 | 596 |
| Experimental lazy Slot, entire lifecycle | 7,596 | 1,589 |
| Lazy with opening time subtracted | 5,204 | 1,198 |
| Lazy with opening and teardown subtracted | 3,061 | 1,087 |
| Lazy with Git, both searches and traversal subtracted, retaining open and teardown | 5,577 | 646 |

The final row assigns four phases zero cost. Even then Linux misses sparse by about 50 ms. That small difference is noisy. A faster index or a better predictor alone is a weak bet. A viable design must reduce multiple costs together. These are accounting exercises with other work held fixed. A different implementation could change overlap, CPU contention and several phases at once.

There are three samples per method per host. The workload compiles a small CRC generator, searches and traverses 921 files in `lib/` and checks a header outside that directory for full projections. It does not build the kernel. See [Mac raw data](vepo-research-2026-12-14/docs/benchmarks/2026-12-14-cold-slots/apfs/life-full.json), [VM raw data](vepo-research-2026-12-14/docs/benchmarks/2026-12-14-cold-slots/btrfs/life-full.json) and the [original study](vepo-research-2026-12-14/docs/benchmarks/2026-12-14-cold-slots/results.md).

## 1. Put complete high-traffic directories on native storage

**Question.** Can a directory be as cheap to traverse as a sparse checkout while serving every unexpected path from the pinned Delta?

Two independent reviews arrived at the same idea. The previous graph experiment populated a small RAM cache. Every directory entry and open still went through the virtual filesystem. Instead, decide **which whole Git subtrees can leave that path**.

- Start with Linux. Extract the complete pinned `lib/` tree to a fresh private native lower directory. Omit exactly that subtree from a read-only Git-backed FUSE lower. Freeze both before mounting. Use [OverlayFS multiple lower layers](https://docs.kernel.org/filesystems/overlayfs.html#multiple-lower-layers) with an isolated writable upper. Apply the requested Delta once, including removals and mode changes. Distinguish initial Delta state from later writes at checkpoint time.
- First give the prototype perfect knowledge of `lib/`. Count callbacks below it. Require native traversal there, correct missing paths, correct unexpected reads outside it, a private Git index, correct status, deletes, cross-boundary renames, symlinks, isolation from a dirty host and isolation between two forks. Preserve the native dependency path whenever setup or dependencies require it.
- Check mount support and visibility first. A namespace confined to one command is a useful `run` trial. An editor opening the reported Slot path from a separate process must see the same tree before calling it a general Slot.
- Charge extraction, mount, index, execution, checkpoint and teardown. If the best possible prediction cannot beat sparse, stop before implementing a predictor. If it can, rank candidates using Delta paths, imports, and previous traversal counts by command and subtree OID. Report first-use and learned results separately.

Source starting points are `crates/vepo-project/src/slot_prefetch.rs`, `lazy_slot.rs`, `linux_overlay.rs`, `git_lower.rs` and `crates/vepo-cli/src/lease.rs`. The current overlay uses the host checkout, which can drift. The proposed fallback must read immutable Git objects. There is no assumed macOS equivalent of this Linux stack.

### A companion experiment for both hosts

The existing native code already tries a matching host index. The lazy code builds one with `git read-tree` when Git first reads the virtual `.git` file. Try reconstructing a clean private index from a stable snapshot of the host's stage-zero entries. Compare their tree against the pinned base, repair divergent branches from Git and discard worktree-specific flags and stat data. Fall back to today's path on unsupported formats, conflicts, races or failed validation. Never share a writable index.

Time the entire copy, validation, repair and first Git command. In the correctness suite require [git write-tree](https://git-scm.com/docs/git-write-tree) to equal the pinned base, match staged entries against a clean reference and confirm Delta edits stay unstaged. Include staged and untracked host changes, a different HEAD and simultaneous readers. Reconstruct or invalidate [cache-tree data](https://git-scm.com/docs/gitformat-index) before trusting it. Lazy first Git was about 240 ms slower than sparse on each platform. The experiment must establish how much of that gap is recoverable.

See `git_lower.rs::ensure_index`, `mac_skeleton.rs` around lines 1662–1691, and `crates/vepo-direct/src/lib.rs` for Git tree and index reads.

## 2. Share a build across Deltas with identical inputs

**Question.** Can eight agents request eight verified results while paying for only two compilations?

The current artifact search walks the first parent for up to 16 hops. A build can have identical inputs across unrelated branches. Conversely, distinct invocations of the same Delta can observe different environments. Use the content required by one explicitly supported task as the key. Start with an in-memory table scoped to one batch, so there is no golden cache to prepare.

- Create eight forks with distinct unrelated edits and exactly two versions of the CRC generator. Pin IDs, resolve the source through `VirtualView::read_file`, and restrict the test to validated fixture variants, a fixed compiler, SDK, flags, environment and relative path. Make the first request for each version compile it. Run eight independent copies in private scratch space and verify every output against an independent native run.
- Give each trial its own binary path. The sequential harness currently writes a single `generator` binary. Reusing that path in parallel could produce a false win or a wrong result.
- Compare against the same scratch implementation without sharing and a native worker. Include an all-unique wave and vary headers, missing-file probes, flags, dependencies, tools and environment. Charge input resolution, waiting, compilation, testing and cleanup. Check wall time, CPU and peak memory. Fewer compilations alone do not establish faster feedback.
- Keep arbitrary shell commands on normal native execution. A general key would have to cover directory listings, negative lookups, path-dependent output, generated inputs and anything observable such as `VEPO_DELTA_ID`. Never reuse a passing verdict on a different candidate.

See `crates/vepo-project/src/lib.rs::find_artifact_cache_dir`, `crates/vepo-direct/src/lib.rs::read_file` and [the transition fixture](vepo-research-2026-12-14/scripts/slot_transition_bench.py).

### A route to less constrained compiler inputs

Two reviews independently suggested this path. For a declared diagnostic check on either platform, give [ClangTool](https://clang.llvm.org/doxygen/classclang_1_1tooling_1_1ClangTool.html) a [filesystem implementation](https://llvm.org/doxygen/classllvm_1_1vfs_1_1FileSystem.html) backed by the immutable Delta view. Serve repository files, directory listings, aliases and failed probes there. Allow controlled SDK reads and private native outputs. First map a single generator source in a fresh helper. Compare with the same Clang build reading native files. Stop if launch, SDK discovery and linking consume the sparse setup savings. Verify diagnostics with the same frontend on a real checkout. Toggle a fork-only header discovered by `__has_include`, leave contradictory host content, and include compiler startup and SDK discovery. Unsupported build scripts and plugins stay on the existing path. This experiment would measure a compiler integration, separate from the stock CLI lifecycle.

## 3. Use the graph to reduce failed integration work

After a failed combined test, the current queue runs individual checks in parallel and then narrows the group. Before launching the whole wave, use failing paths and symbols to identify one eligible suspect, discount inherited edits, and test the recomposed group without it. If that passes, check the suspect alone. Otherwise revert immediately to the existing procedure. Only try this where selection policy and ordering permit it. Pin all IDs and verify the exact final tree before any publication. A hint never proves causation.

The [earlier review](vepo-research-2026-12-14/research/07-performance-and-ux-review.md) observed nine serial checks for four Deltas on an older revision. The archived implementation now has parallel checks. Test eight Deltas, an incompatible pair, a misleading diagnostic, dependent changes and an all-pass wave. A correct guess could take three checks including the original failure. Reject it if the extra serial check costs more time than it saves or changes acceptance semantics. See `crates/vepo-cli/src/main.rs` around 4782–4895 and `crates/vepo-cli/tests/e2e.rs` around 3335–3431.

## Benchmark controls that could change the decision

- Compare the live worker against a **retained sparse worktree** applying the same successive edits as well as a newly created one. The existing paired test measured reopening a warm vepo lease versus keeping it. It did not measure this retained Git baseline.
- Charge worker allocation, shutdown and idle memory to the entire sequence. Keep first-ever, learned, cached-base and live results separate. In the recorded Linux samples live took 682, 469 and 303 ms versus sparse at 676, 596 and 452 ms. The Linux median advantage against new sparse directories was not universal.
- Run a single verified candidate on a reusable fixture with fresh per-trial state. Then compare survivors in rotating order against native, sparse and a plain checkout. Run the full interleaved suite for finalists. Preserve the original tests, memory and disk accounting, lockfile checks and out-of-cone probes. Report any narrower task in its own table.
- See [research harness instructions](vepo-research-2026-12-14/docs/LAZY_SLOTS.md). The archive is a point-in-time source copy. Verify the current checkout's publication, capture isolation and dependency handling before implementation.
