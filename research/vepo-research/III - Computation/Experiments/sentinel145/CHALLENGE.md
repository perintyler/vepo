2026-12-19T18:18:38Z
# Independent challenge of the diagnostic budget frontier

Inference cost unknown. Paper argument only.

Let C count all submitted positions and R count replies that repeat a known missing path. The model has p independent fair availability bits, private first-loss replies, arbitrary payloads, exact singleton reports, and at most two successes on every input. For fixed B>0, the asymptotic infimum of E[C]/p with E[R] ≤ Bp is 1/2 + f(B). The same infimum holds with R ≤ floor(Bp) on every input. Define

    b_w = 1 / (2(2^w − 1))
    a_w = (w+1) / (2(1−2^−w)).

The graph of f joins (b_w,a_w) linearly for consecutive integers w≥2 and is flat at 2 for B≥1/6. At B=0 any admissible sequence has unbounded E[C]/p as p grows. More generally a budget R with E[R]=o(p) excludes a bounded linear position coefficient.

## Converse

At any history, unexposed bits are still independent fair bits. On a call containing a known missing path, let w be the number of distinct unknowns before the earliest known missing path. The expected number of exposures is e_w=2(1−2^−w), the repeat probability is 2^−w, and the call costs at least w+1. Known healthy entries, duplicate entries, and a tail after the sentinel can add positions without improving these figures. For w=0 exposure is zero and discarding that call from the bound only weakens it.

On a call without any known missing path, the probability of success is 2^−w and expected exposure is at most two, with w counting all distinct unknowns in the list. For w≤d, the expected call count is at most 2^(d+1), since the conditional success probabilities sum to at most two in expectation. For w>d, the expected call count is at most E[C]/d. Along any sequence with E[C]=O(p), set d=floor(log₂(p)/2). Calls without a known missing path then expose only o(p) bits in expectation. These estimates also hold after conditioning on independent policy randomness. Exact reports must determine all statuses, since either assignment to an unexposed bit is consistent with the transcript.

Sentinel calls consequently expose p−o(p) bits in expectation. Weight their widths by expected exposures. Their cost per expected exposure is bounded below by the corresponding mixture of a_w, and their repeat count per expected exposure is the mixture of b_w. This includes history-dependent groupings and widths. The segment slopes between consecutive w and w+1 are −(2^(w+1)−w−3). Since a_1=a_2=2, the lower convex nonincreasing envelope is f. The vertical asymptote at zero proves the unbounded-coefficient case by applying the lower bound at arbitrarily small fixed positive budgets. Finally every healthy payload requires a position in a successful list, so successful calls cost at least p/2 in expectation. They are disjoint from the sentinel calls already charged.

## Attainment and exceptional masks

Start with a fresh prefix of length min(p, ceil(5 log₂ p)). A failure supplies a known missing sentinel and exposes an initial prefix. The first call costs O(log p), and success is an exceptional event of probability O(p^−5) asymptotically. If it succeeds, query the entire remaining outstanding unknown set, removing each diagnosed missing path until success or exhaustion. This costs O(p²), spends no repeats and requires at most one additional success. Otherwise split the remaining unknowns into consecutive blocks and allocate block lengths by the convex mixture of exposure rates. Within a block use the next w unknowns followed by the sentinel, truncating at the block boundary, and advance by the number exposed. At most one clipped call per block reveals the end, with at most w clipped calls if earlier clipped calls fail on a fresh position. For fixed B the expected costs and repeats thus differ from the target multiples of block length by O(1) per block. Finish by submitting every known healthy pending path once, if nonempty. This uses only one success on the normal branch.

For a hard cap, choose a mixture with rate B−p^−1/4 for sufficiently large p, or use pairs when B exceeds 1/6 by a fixed amount. Switch to the full outstanding set and delete fresh failures once the repeat cap is reached. On the sentinel branch no success has yet occurred. The fallback omits already diagnosed missing paths, consumes no repeats and costs at most O(p²). In the hypothetical uncapped run, in each block the per-call repeat indicator less b_w times the exposure is a martingale difference away from the clipped boundary. The finitely many clipped calls contribute O(1) because the widths remain bounded for fixed B. The centered increments are bounded, and there are at most p calls since each exposes at least one status. Padding with zeros yields a fixed horizon for the bounded-increment martingale inequality. In particular, the probability of reaching the cap is at most exp(−Ω(√p)), with slack of order p^3/4 after rounding. This makes the expected cost of the fallback o(p). The cap includes rare all-healthy, all-missing, and unusually repeat-heavy inputs. The hard cap implementation therefore also attains the expected-budget frontier.

This argument concerns submitted positions and repeated diagnostic replies. It leaves exact finite optimal policies, framing overhead, and dictionary size open.
