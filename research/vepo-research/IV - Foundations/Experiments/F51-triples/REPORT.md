# Sharp capacity of a guaranteed trace batch

Fix m different same-length texts. A deterministic tree branches on any one-coordinate subset test. It has at least k reachable leaves, 1≤k≤m. Before any replies, how many probes can be guaranteed to reach different leaves? The **maximum over all languages** is

    1                                       if k=1
    2 + floor((k−2) / floor((m−k+2)/2))    otherwise.

Binary words suffice with unrestricted length. In particular any guaranteed triple requires m≤3k−5. More feasible software states at a fixed trace count can obstruct safe parallelism. The formula is an upper bound for an individual language. One-hot texts may admit just one probe even at k=m−1.

## Reduction to boxes

For two probes let their box consist of all feasible words using one of their two values at each coordinate. If a leaf contains both, it contains the whole box, by induction over the tests on their shared path. Conversely test this box coordinate by coordinate, stopping on failures and skipping vacuous splits. The exterior cells may be refined to singletons. Thus a common leaf is possible exactly when the exterior contains at least k−1 words. If exact k is required, stop the splitting at k. Distinctness is guaranteed for a whole batch iff every pair has at least

    r = m−k+2

words in its box. This is a Hamming interval restricted to the feasible language. Compare the empty-rectangle graph setting in [On the Rectangles Induced by Points](https://sarielhp.org/p/23/rect_delaunay/rect_delaunay.pdf). Our statistic is a minimum pair population on an entire chosen set. No priority claim.

## Extremal proof

For fixed b≥2 and r≥2 set t=floor(r/2), ε=r mod 2. The minimum population supporting b probes with all pair boxes of size at least r is exactly

    bt+ε.

For b=2 immediate. For b=3 the three boxes have at most one common word, since only a majority symbol can belong to all three pairs at a position. The sum of sizes is at most 2m+1, which proves m≥ceil((3r−1)/2)=3t+ε.

Induct for b≥4. If some position permits a two-way grouping of its alphabet with at least two selected probes on each side, partition **the entire population** accordingly. Each within-side pair box stays wholly on its own side. Induction uses the same absolute r on each, giving at least bt+2ε in total.

Otherwise every coordinate has a consensus symbol on at least b−1 selected probes. Indeed any group of size two through b−2 gives a split, and if all symbols occur once combine two. Assign each nonconsensus word to one arm indexed by a selected probe. Choose a position where the word deviates. If its symbol is represented there by a probe, that probe is unique, so assign it there. If not represented, assign arbitrarily since the word is in no pair box. At most one consensus word remains unassigned. Every pair box is contained in its two arms plus that possible center.

With no center, summing the pair inequalities gives m≥ceil(br/2)≥bt+ε. With a center the arm sizes have pair sums at least r−1. If ε=1 their sum is at least bt. For ε=0, either all sizes are ≥t or a smallest size t−a with a≥1 forces all other sizes ≥t+a−1. In the latter case their total is at least bt−1. Adding the center proves the result. Sol triple_bound independently supplied the triple intersection and integer arm bound. Its separate estimate for a split did not give sharpness. Keeping the absolute pair threshold in both smaller instances closes that case.

For attainment use b private blocks of t bits. In block i include t words with a nonempty initial run of ones of lengths 1 through t, everything else zero. Select the longest word per block. Include the zero word iff ε=1. Each selected pair encloses both blocks' words and any center. Additional words cannot decrease pair counts, and can be supplied in fresh coordinates. Solving the inequality for b gives the displayed capacity at the specified m,k.

## Exact menu planner

In research/foundations/safe_batch.py, first invoke F49's polynomial pair test. If it fails, one text suffices. For k≥3 enumerate distinct texts with occurrence witnesses only up to 3k−4, by capping suffix dictionaries. Reaching that threshold proves a pair is optimal. Otherwise build the safety graph explicitly, using the sharp bound to stop a maximum clique search. This is fixed-parameter tractable in k even though F48's unbounded problem is NP-hard. It is exponential for large k in the smaller-language regime. No access to labels or trials on the unknown observer is needed. The caller must justify the trace model, source availability and the lower bound k separately.

All 36692 candidate subsets across feasible counts in the tested three-bit and two-position mixed alphabets agreed with the exact planner. The binary construction met the bound for all 210 settings with 2≤k≤m≤21. A 64-bit menu with repeated occurrences and 2^64 different outputs gave a pair at k=3. Aggregate 48328 charges including reserve under 190000. No timing or inference cost claim.

Saved 4beb0b6841329c8672ba8690a325da6690aa46909c2c8a353ff695712aa10a62, parent fa6917942b198392f820499d40b7f43b525cb41d6f573a54d6d65d0d93b6922f, Git d6036f206787580a4b0f6d8548b43e1579589ecf clean 2bb27f6 Python 3.13.12. Scoped configured check ran formatting only. Saved syntax, documentation example and 62 direct Python tests passed. Replay python3.13 -B verify.py in evidence folder. Manifest 0848238190a5e0edc06c6ca04306c5d98c92ccb77306d8b544655ffb0bfef15c.

Next ask how the answer changes if predictors only promise a large expected number of new leaves under a private randomized batch.
