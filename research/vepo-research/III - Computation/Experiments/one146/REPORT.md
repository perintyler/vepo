# One redundant reply changes the cost of a compressed dictionary

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Private first-loss rows, fair independent availability, arbitrary independent reports, all singleton outputs. A deterministic row-local policy with at most two successes can use at most 2^(p−s) distinct ordered lists over all masks. Let s=floor(p^a) for fixed 0<a<1 and L=log₂(p/s). Count submitted positions including failed requests. Without repeated errors distortion144 gives asymptotic mean ps/(2L). With one repeated error allowed on every input the optimum becomes

    (p/2) [log₂ p + log₂(s/L)] + O_a(p).

With only a mean constraint of at most one repeat, it becomes (p/2) log₂ p + O(p). The upper bounds also satisfy the ceiling on physical calls at saturation. These are statements about deterministic policies without cross-row prediction.

## Why the hard cap costs more

A short request has width <d=floor(s/(8L)). An extra means a success or repeated error. There are at most three extras. Except for a family of masks of probability 2^(−Ω(s)), no short call can occur after one short extra. Indeed change all previously unknown positions of this new call to healthy. It now spends another short extra. At most one other successful list B, possibly empty, can have occurred anywhere in the resulting trace. Off the two short lists B must coincide with the original healthy set, even with overlap and regardless of where B occurred. The Hamming ball count is

    (2^(p−s)+1) 2^(−p) Σ_{i≤2d} binom(p,i) ≤ 2^(−Ω(s)).

This is the dictionary argument of distortion144 extended to a *count of short extras*. Sol gave a different proof of the leading term via two stopping phases in CHALLENGE.md. The saved review has damaged mathematical escape sequences. The proof here stands independently.

Let u count unknowns. Charge potential G(u)=du/2 once a short extra has occurred. Before then use

    F(u)=(u−√p)₊ [log₂(ud)−C]/2,

zero for u≤√p and fixed C sufficiently large. Both are zero at completion. The [first-loss process](https://proceedings.mlr.press/v37/kveton15) reveals mean ≤2 statuses per step. Accordingly each long query covers its expected drop in G, and in F by the derivative bound. For short queries in G allow an artificial charge of d per call. Total expected artificial charge is ≤d(p+3)2^(−Ω(s)) by the mask bound. This avoids conditioning the status distribution on a good event.

From F at u>√p, write q for the number of fresh positions before the first known error, or all fresh in the list if none. The mean drop within F is bounded by log₂(ud)−C+O(1). When q>u/2 the width suffices. Otherwise on the extra branch of probability 2^(−q), u−q unknowns remain and G exceeds F by at least c u d for an absolute c>0 for large p. Thus the query price plus discounted change of potential is at least

    q+c u d 2^(−q) ≥ log₂(ud)−O(1).

This covers the drop. Below the threshold no payment is required for F. Telescoping proves the refined lower bound since √p log p=o(p).

For the mean-only lower bound let N be expected calls. We have N≥p/2. The sum of conditional extra probabilities in expectation is ≤3. Jensen over all call occurrences gives 3≥N·2^(−E[cost]/N), proving the claim even with arbitrary ordering.

## Causal upper bounds

Use S=s+2. Submit the first S positions. On success retry the entire remaining suffix dropping its losses, costing at most p² on an event of probability 2^(−S). On failure use that known lost path as a sentinel. Repeatedly probe the next w fresh positions then the sentinel, clipped to the fresh suffix. Every fresh failure advances the known prefix. If discovery finishes, retrieve healthy paths in two balanced blocks. For a mean cap use w=ceil(log₂ p)+2 and keep going after repeats. Full-width repeats have mean at most p·2^(−w). A clipped repeat requires the last path to be healthy and can happen at most once, contributing at most 1/2. At most r+R+1 calls are needed before final collection on a mask with r losses and R repeats. This gives the mean-budget upper bound.

Under the hard cap use w=ceil(log₂(p g)), g=ceil(S/(b−1)), b=floor(L−2 log₂ L−4). If a repeat leaves fresh positions, stop using the sentinel immediately. This event has probability ≤p·2^(−w)≤1/g. Both successes remain. Invoke the one-sided covering construction of distortion144 from the exposed prefix. For clarity, m=g b(2^b−1), Q=ceil(2 log₂ p). Probe Q fresh positions, clipped and extended at least through S, plus certified healthy paths among the first S until m statuses are exposed. Then instead include the ≤g deletions from the first m healthy mask. A deletion in each block of b copies of each nonzero b-bit column cancels the syndrome if a suitable healthy column is available. Otherwise omit the deletion. The [direct-sum covering principle](https://people.math.sc.edu/cooper/codes.pdf) and elementary syndrome count give ≤2^(m−S) possible retained masks. On success retry all outstanding paths to completion dropping losses. If no fresh remain at a decision, submit the indicated pending group if nonempty and then the rest. From any prefix the mean fallback is ≤(p/2+1)(Q+g)+(m+1)S+2p=O(pg). The certificate uses only fair independent unread statuses, so the contribution is O(p). Sentinel calls cost at most (p/2+1)(w+1) in expectation. Initial and final collection cost O(p).

Process first probes, then sentinel groups by increasing prefix length, then balanced retrievals and fallback discovery groups in increasing prefix length. Delay full retries from the initial success branch and combine with all other final retries by decreasing list length. Within each group bucket exact ordered lists. Initial and sentinel groups need O(p²) calls, balanced collections ≤2·2^ceil(p/2), and fallback discovery ≤(p+1)2^m. All retries either lack the first S positions or retain a code center on m positions throughout failures, requiring ≤2·2^(p−S) calls together. The sum fits the bound eventually.

## Checks and limits

Python 3.13.12. Run nice -n 15 python3.13 -B on test.py, merged.py and bound.py. The first two used 2026252 and 1934277 model submissions. At p=14,s=4 (1024 calls permitted) a fixed S fallback with Q=3, w=2 produced 838 distinct lists. Separate retries used 1172 calls, failing the physical limit. Merging the two retry phases gave 917 with identical mean 41.8544 positions and 0.92749 repeats. No repeats with the same fallback used 43.3062 and 766 calls, balanced blocks 45.5 and 254. A six-position cover at w=2 achieved 37.2560 but required 3247 calls. A mean-budget w=4 control achieved 43.8220, 571 calls and 0.782 repeats, exceeding one repeat on 2372 masks. Small parameters illustrate feasibility and losses, not asymptotic constants. Arithmetic only for a=1/4,1/2,3/4 and log₂ p=64 through 1024 gave conservative hard upper bounds within 3.34 positions per path of the refined expression. No native execution.

The short-extra lemma suggests a broader equivalence between spending a success and repeating a diagnosis when the dictionary forces two large retrievals. Its next test is a uniform tradeoff across budget types.
Evidence manifest SHA-256 0c887f18fe020cf85c233f3db8ef952d7e0ba6f7b5875a6c9ebbeea8c3a0b56b.
