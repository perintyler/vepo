# How many distinct proposals will a batch yield?

After checked R15 (corrected SHA-256 92f12633cfeb48634958f35b924adb4c40a09f1d326c78e79c9dc5c48bec5edf), Foundations asked if an optimizer needs exact distinct counts to forecast parallel diversity. Suppose m independent draws with replacement, each distributed on length L texts by the same known law. Distinct texts stand for units of useful work only when the downstream observer really permits this sharing. The [occupancy formula](https://arxiv.org/abs/math/0701718) is D=Σ f(p_x), f(p)=1−(1−p)^m. The masses may aggregate many histories. No IID claim about real agents.

## Deterministic approximation

For any positive integer k, compute an interval containing D whose upper endpoint is ≤(1+1/k) times its lower endpoint. For a fixed alphabet this takes O(1+LkD) prefix mass queries. Except at the root and singleton leaves, stop on mass p when mp≤1/k. Charge the descendants together in

    [mp−binom(m,2)p², mp].

No output in the subtree can appear without a draw there, and any such draw contributes at least one distinct text. Bonferroni on the chance of at least one draw gives the lower endpoint. Relative width meets the target since (m−1)p/2≤1/(2k). Otherwise branch on the next symbol. Each expanded prefix has a hit chance at least 1−exp(−1/k)≥1/(2k). The sum of prefix hit chances at any depth is bounded by D, since distinct prefixes require distinct texts. Thus at most 2kD expansions per depth. Summing disjoint intervals preserves the factor. Report D=m=1 immediately for a single draw.

For positive integer menu weights the conditioned total weight W and exact prefix masses follow by suffix-length dynamic programming and forward extension. Keep distinct in-progress (site,word,position) tokens, summing path weights to the same token. Settle empty words in increasing site order. At a single live token jump its entire forced run. Mass 1/W already identifies a singleton. This is polynomial work per visited prefix. Treat m in binary. For leaves round the no-hit probability outward to units 1/Q for a power of two Q>16mWk. Compute its m-th power via binary powering with outward rounding after each multiplication. In the expanded product of m factors, endpoints stay in [0,1], so the sum of input errors plus one unit per internal node bounds each side by 2m/Q. Hence width <1/(4Wk) and the lower bound exceeds half the true hit probability (at least 1/W before rounding). This avoids Θ(m)-bit powers. All terms share denominator dividing QW². No claim of polynomial cost in log m when D itself is large.

## Prefix lower bound

Fresh Sol yield_review independently constructed the hidden-prefix adversary and checked the depth regime. For m≥2, 1≤h≤m/2, ε≤1/1024, put mass 1−h/m on a known word under 0. Let K be the largest power of two at most (m−1)h/(256mε). Put mass p=h/(mK) in each of K buckets beneath 1 at depth b=1+log₂ K. Then p≤1/m. Answer a strict descendant query to the current live prefix of a bucket with zero, extending that prefix by only the first opposite bit. Any containing prefix gets its predetermined total. Earlier replies remain consistent. Even naming a full word advances at most one bucket by one step.

Below K(L−b)/2 calls, at least half the buckets can still split. Complete each with one atom, or split each unfinished atom equally in two. Both D values lie in [h/2,1+h]. Each split adds at least m(m−1)p²/16 by considering exactly two bucket draws, one on each child, and using (1−p)^(m−2)≥1/4. The gap is at least 8εh. Even two-sided factor intervals are disjoint. Thus Ω(LD/ε) deterministic queries may be necessary for L≥2b, even at small D. This lower bound concerns arbitrary prefix oracles. Explicit menus or suffix equality information may be far easier.

## Evidence

At 13913b00c2c9492037253187c1b8052daef1c332a374f0800da8b74766980f1c, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6, Python 3.13.12. From Slot set X to Algebra Experiments, export PYTHONPATH="$PWD/research/delta-algebra:$X/17-wire", run python3.13 -B on check.py, history_trial.py, panel.py in 49-yield and compare to small.txt, git.txt, panel.txt. Assertions enabled.

11,728 exhaustive and seeded weighted checks including empty strings and coincident words, 12,086 enumerated vectors. At 1,000 draws on 90 fair binary decisions, interval [969.51 rounded down,1000] with 32,767 prefix states despite 2^90 texts. Two-output skew ran through 2^2000 draws, including a 2^500 weight. Exact finite truth used for small and uniform cases. The huge-draw control checks range and certificate width.

First Git sampling budget returned no nontrivial families. Follow-up on consecutive triples with nonempty changed first pair each ≤15,000 bytes, cumulative alignment 1,998,564 bytes. Like 40, independently offer old/new on aligned hunks, here length change ≤32, total spread ≤256. Condition on new length. All seven admitted cases were small enough for direct verification. 4,398 vectors before conditioning. All 86 surviving vectors were distinct and resolved without pruning, with 4,426 visited prefixes, 65,347 forced byte steps jumped and 7,240 individual byte transitions. On the largest case 128 workers choosing uniformly from 70 texts yield [58.9018,58.9031] expected distinct. Source acquisition and alignment excluded from these predictor counters. Zero collisions between different balanced vectors motivated 50's structural decoder. A next direction is predicting the entire distribution or removing work when observed labels coarsen text equality.

Evidence manifest SHA-256 82761fb30eff878ccd99ed1345ab53a965b39c1d31a0f4e5dad87c55b1413e54.
