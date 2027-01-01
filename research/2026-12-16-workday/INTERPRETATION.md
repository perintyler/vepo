# How to read the comparisons

## Three different costs

**Setup.** Each first visit prepares the task, changes tracked source and validates it. With a retained worktree, this allocates one complete checkout per task. With two recycled directories it pays for checkpoints during the first pass. A directory available on the first visit can matter more than rapid reassignment on short-lived projects.

**Return.** One lane is idle while the other gets foreground work. The source clock covers selecting a parked task, checking its outstanding edit, writing a new one and reading it in a child process. Same-task visits are reported separately. A retained task already has its own directory. A recycled directory must save and replace the previous task. These are different ways to satisfy the same request. The measured single-file checkpoint is especially favorable to Git because the harness knows which file to add. The comparison does not price a human finding untracked files, preserving partial staging or deciding how to park edits.

**Retention.** The disk counter records how much the whole volume grew after the baseline primary checkout. It includes caches under the disposable home. The plain and tuned recycling lanes normally use the primary as worker zero. The matched variants instead keep the primary unused. Sparse Git changes the initial checkout from full to partial and can release more space than the extra sparse worktree allocates. Compare like end states before treating the numbers as savings. APFS sharing, deferred reclamation, and unrelated writes can change the volume counters between samples. The Mac kernel results are from a case-sensitive APFS disk image to avoid the 13 path collisions in the ordinary checkout. The small repositories use native APFS. Btrfs on a loop device is a diagnostic only.

## Questions the pilot cannot settle

- Whether the system reliably preserves all working state. The selected bytes, mode and outputs are checked. An arbitrary full-tree change, a staged-only edit or a stale shell can still escape these checks.
- Throughput under concurrent edits. The trace keeps two directories active but gives one operator the foreground. The sibling is checked between visits. Parallel writers need a separate trace and failure audit.
- Impact of editor indexes, large installed dependency trees, recovery operations or a real day's idle time. The Vue executable probe runs two real shared modules using Node and the Rust probe uses two build targets. Neither models every developer workload.
- Precise tail latency. The p95 column is descriptive. A single eight-visit execution run has only four parked returns, so its p95 is the maximum. Re-run with more rounds and a measured noise control before comparing small differences.
- Whether a prior failure predicts a future one. The constructed graph sample contains no repeated pair. The real sample contains accepted merges, which systematically underrepresent failed integrations.

## Follow-up experiment

Preserve the host checkout for all tools. Repeat the same sequence for two and four working directories, against the same small set of hot tasks amid 16 parked tasks. Include an operator who revisits one task frequently and one who cycles evenly. Compare the end-to-end sum of preparation, time to correct output, and cleanup at a fixed disk budget. Log checkpoint, watcher flush, rescan fallback, Git index validation, and projection time separately. Verify a full independent tree manifest before trusting speedups, including staged-only edits, same-size writes with preserved timestamps and tracked paths with dependency names. Require zero incorrect output. If signal delivery is uncertain, preserve the rescan fallback and record the cost.
