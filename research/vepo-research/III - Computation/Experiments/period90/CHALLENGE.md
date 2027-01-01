# Independent challenge of the three-block periodicity index

UTC 2026-12-19T15:25:47Z. Inference cost unknown. Paper review of the raw-symbol claim at Vepo reference `be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb`.

## Arbitrary query displacement

The proposed bit suffices for exact raw periodicity when each window has length `3W`, its stride is `W`, and `1 ≤ p ≤ P ≤ W`. Inspect every bit for a full window contained in the query. If one is zero, reject, because a `p`-periodic query restricts to a `p`-periodic window.

For consecutive positive windows, let the accumulated union have period `a ≤ P` and the next window have a witness period `b ≤ P`. Their overlap has length `2W ≥ a + b`. Choose `a` consecutive positions `x` in the overlap for which `x + b` remains in the overlap. Equality at `x` and `x + b` shows that the first interval's `a`-residue pattern is invariant under addition of `b` modulo `a`. Its symbols therefore depend only on the residue modulo `d = gcd(a, b)`. Swapping the roles of the two intervals gives the same conclusion for the second. The overlap contains representatives of all `d` residues, so the patterns agree and the union has period `d ≤ P`. Induction applies to every consecutive run of positive windows.

Let `U` be the union of all full windows in the query. The pairs `(x, x + p)` internal to `U` have consecutive start positions. Their equality depends only on `x mod d`, so checking the first `min(P, |U| - p)` starts covers every residue that occurs. Neither a witness period nor its residue pattern is needed as stored advice. The uncovered prefix and suffix each have length less than `W`. A query pair with an endpoint outside `U` starts in the uncovered prefix or ends in the uncovered suffix, so there are fewer than `2W` more pairs. If there is no full window, the query length is less than `4W` and direct checking suffices. The total is `O(W)` raw symbol probes, including repeated probes.

## Metadata accounting

Logical storage is one bit per fully contained stride window of the parent, at most `O(n/W)` bits. Window addresses and edge handling use `n, W, P` and the query coordinates. The bound assumes these scalars are available, and excludes reading advice from the raw-parent probe count. A query may inspect `O(1 + |Q|/W)` bits of advice for query span `Q`, so the proof supplies no `O(W)` bound on total query work. A direct setup can read the parent in one pass using a rolling `3W`-symbol buffer, checking each candidate period within each window for at most `O(nP)` symbol comparisons. If raw symbols are bytes, the symbol-probe bound is also a byte-probe bound.

## Overlap weakened to one block

Set `W = P = 3`, window length `2W`, and stride `W`. On the baseline parent, alternate blocks `bab` and `aba`. Every two-block window and the whole parent have period 2. Replace any one interior `aba` block by `bab`. Its two adjacent windows become `babbab`, each with period 3. All remaining window bits also stay positive, and the whole-parent query at `p = 2` becomes negative. The same query coordinates and all advice bits are shared by the baseline and each single-replacement parent. An exact deterministic algorithm's accepting transcript on the baseline must probe a differing position in every candidate `aba` block, or it would accept the corresponding replacement. The number of candidate blocks grows linearly in the parent length with `W` fixed. Thus one-block overlap fails even with arbitrarily placed adaptive raw probes and unrestricted inspection of the same advice bits.

The proof concerns static raw symbols. Extending it to compressed keys would require accounting for how their symbols, coordinates, and access costs are obtained.
