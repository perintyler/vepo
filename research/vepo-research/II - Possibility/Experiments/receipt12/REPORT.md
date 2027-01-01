# From a target failure to independent file receipts

2026-12-19, receipt12 after verifying Round 3. The native joint fixture belongs to the Director. This is an exact abstract decoder contract and an adaptive scheduling result.

## What can be recovered

Let a world specify every requested label including path, target, parse payload and availability. A transcript is a sufficient key iff equality of transcripts implies equality of the desired vector on allowed worlds. Necessity follows because a decoder would return the same vector. Sufficiency follows by choosing that unique vector for each attainable transcript. For arbitrary independent readable labels, every label must actually be emitted, or a certified identical complete input must have an available deterministic result under the same contract. Identity alone without the result or its computation does not provide the answer. If immutable IDs and full content are available for computation, the model must count reacquisition and evaluation. Payload independence here is an oracle assumption, not a claim that one immutable file has two deterministic parses.

Consider (syntax.ts, guard.ts) with labels (parse error, U) versus (clean, U). Both can return the same target-level unavailable status, even with the offending guard named. The suppressed file cannot be decoded from that status. A labeled unavailable **target** is not a labeled unavailable **file** for every path. Reordering preserves this loss under atomic suppression. Even the cleaner countermodel (U,U) versus (clean,U) can keep a pinned syntax file unchanged and alter its availability when only the guard failure is exposed. A path label, a guaranteed isolation boundary, the full requested metadata, and a stable availability policy matter. Never infer a missing site's cause unless the contract identifies it. Fresh acquisition is still mandatory where required. No later probe can reconstruct a transient past event without a stable snapshot, equivalent schedule promise or retained per-request trace.

With two designated failed targets known to lose only the guard, the repair is one additional singleton syntax vector on those two targets, or one over all four if required. If just a target error is labeled and neither path is known, both singleton vectors suffice and can be necessary. Two paths with a single stable but unnamed loss permit inference of an unavailable **bit** from a successful singleton and the earlier failure. That does not transfer detailed file diagnostics. Independent per-path failure boundaries preserve labels without cross-path inference under a matching source schedule.

This challenges extending Foundations' named outcome cover to partially suppressing outcomes. Computation charges every required acquisition. Algebra's equality on atomic failure deliberately excludes the first diagnostic. The observation boundary changes all three transfers.

## Stable repair as a covering problem

Fix known missing positions. Each query takes a common set of paths. A row emits all its requested independent values if wholly readable and otherwise emits none. Any such query covers a rectangle of ones in the readability matrix. Conversely a rectangle of ones can be obtained, possibly with extra rows, by asking its columns. Every unknown readable cell requires coverage, even adaptively on every transcript, by changing just its payload. Thus minimum repair is the smallest cover of the required cells by all-readable rectangles. For all readable cells this is classical [Boolean rank](https://drops.dagstuhl.de/storage/00lipics/lipics-vol241-mfcs2022/LIPIcs.MFCS.2022.56/LIPIcs.MFCS.2022.56.pdf). This is a count of common path-vector requests, not sessions, target count, physical reads or parse invocations.

For n≥2 paths and at most one named missing path per target, a failed full vector identifies f distinct missing paths across affected targets. Let s(f) be least positive q with C(q,floor(q/2))≥f for f≥1. Exactly s(f) repair requests suffice if f>0, and zero for no failures. Assign each missing path the subset of positions where it is tested. For two distinct missing paths x,y the row losing x needs y somewhere outside x's support, and conversely. These f sets form an antichain. A uniformly random permutation has at most one of them as a prefix set. Summing the reciprocal binomial probabilities proves the central binomial bound. Assign distinct middle-layer supports and give all other paths full support. For f=1 omit that missing path and ask all others. Before knowing losses a fixed batch needs exactly s(n) by the same ordered-pair argument, even on one target. It must also reveal each missing identity, which the nonempty middle-layer supports do.

## An adaptive capacity separation

My initial conjecture for t targets was min(s(n),1+s(t)). It survived all small trials. A fresh Sol challenger refuted it on 11 paths, 7 targets, five requests, by changing the unresolved supports after a second answer. The following extension gives an infinite family of exact capacities.

Write C=C(2r,r), L=C(2r,r−1), r≥2. With q=2r+1 requests and

    C+1 ≤ t ≤ L+1+C/2

the maximum number of paths is exactly **2C**. A fixed schedule handles just C+L. At five requests these are 12 versus 10 for seven or eight targets. At seven they are 40 versus 35 for 21 through 26 targets.

First ask a group A of C paths, leaving B of C paths. Let K be the distinct misses revealed. Paths in A outside K get full support in the last 2r positions.

* If |K|≤L, give K distinct (r−1)-subsets of these positions and B all r-subsets. Rows missing in K receive all other paths, since no other support is contained in theirs. A row missing in B already got A and can distinguish every other B.
* Otherwise give K distinct r-subsets. Include all B in the first remaining request. At most t−|K|≤C/2 distinct B misses appear. Give these distinct (r+1)-subsets containing this position. There are C(2r−1,r)=C/2 of them. Give all other B full support. This agrees with the already issued request. The same containment argument completes the decoder. Clean rows also get all values. The proof uses labeled missing paths and one stable loss at most per target.

For the upper bound if the first query includes C+1 paths assign them as distinct losses to C+1 targets. Each loses the first answer. Their remaining supports must form an antichain of size C+1 on 2r positions, impossible on that very transcript. If the first query omits C+1 paths assign those as losses instead. The first request gave no information on any of those paths. Again an antichain of size C+1 is necessary. Hence at most 2C. For even q and t above the analogous central coefficient of q−1, the identical upper bound is attained by a fixed schedule via Pascal's identity. No general adaptive formula outside these ranges is claimed.

## Verification

The script tested 6,561 ternary four-target two-path grids. Target-only coalescing produced 625 distinct transcripts, 256 grids fully clean of missing inputs, and split requests recovered every vector. Two exact cover searches agreed on all 5,050 availability matrices with one through three rows and one through four paths. Constructive one-loss checks through seven paths. For adaptive search, all targets still unrevealed share the same untested paths. Enumerate any distinct subset of fresh losses and retain suppressed obligations per revealed path. Duplicate losses add no additional obligations and can only reduce the unrevealed count, so it suffices to enumerate one target per distinct loss and let others remain unrevealed. All 12 cases n=2..5, t=1..3 met the initial prediction. The separate adaptive script verified 10,896 distinct loss-set cases at n=11,12 and t=7,8, using 352,480 row-query checks, with query consistency on shared histories. It also checked parameter arithmetic through r=32. No native execution or timing. Inference costs unknown.

Unchanged vfr-1219-possibility c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae, Git d6036f206787580a4b0f6d8548b43e1579589ecf, CLI and MCP clean 2bb27f6. Python 3.13.12, deterministic. Prior configured checks stopped at three nested lease tests. Evidence SHA-256 f251dc0c990cab740e0515ced20e01f3ed4fb416097175c71f75f40c0bb88c90. From Experiments/receipt12 run

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B receipts.py | diff - results.txt
    python3.13 -B adaptive.py | diff - extended.txt

Next test the residual parameter gap and adversarial changing availability. Independently, determine which real Vepo edit families require genuine higher-order clauses.
