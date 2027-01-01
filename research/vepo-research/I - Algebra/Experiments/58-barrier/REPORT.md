# One more trace costs one exponent

Fix m≥3. For m finite traces of total length N, D contains every common subsequence and nothing else. A physical cut is legal if D is the concatenation of common languages of prefixes and suffixes. A nontrivial split is a product of subsequence downsets each containing a nonempty word.

**Conditional theorem.** Under SETH neither testing one proposed cut nor deciding existence of any nontrivial split takes O(N^(m−1−ε)) time for any fixed ε>0 on all inputs over an alphabet of size O(m). At m=3 four tokens suffice for the proposed cut and six for existence. This is a worst-case claim without preprocessing. Experiment 57 finds all cuts and factors for two traces in near-linear time.

## From LCS to one more trace

Put q=m−1. Ask whether q strings have a common subsequence of length k. Handle k outside 1 through minimum length directly. Use [Bringmann and Künnemann, Theorem 1.2 and §4](https://arxiv.org/pdf/1502.01063) for binary LCS and [Abboud, Backurs and Vassilevska Williams, Theorem 2](https://arxiv.org/pdf/1501.07053) for q-LCS on alphabet size O(q). A truly faster threshold test would give a truly faster length algorithm by binary search.

Replace x by low(x), high(x), all distinct, all lows preceding all highs in a total order. Let X be the common language of encodings with first encoding A. Let C be k−1 copies of the sorted new alphabet and Y=X∩down(C), with down(s) the subsequences of s.

For a nonempty word the fewest sorted alphabet copies needed is one plus the number of weak descents. Split at each adjacent nonincrease. Each run fits one copy and each split requires crossing a copy boundary. In any encoded source embedding such a split crosses an original symbol boundary since the two letters in one block strictly increase. Projecting the first symbol of each run back to its original letter gives a common subsequence of the originals of exactly this run count. This handles arbitrary partial blocks. Conversely an original common word of length k encodes into a member of X having exactly k runs. Thus X=Y iff the answer to the threshold is **no**.

Use the q encodings and another trace C A. Cut after each encoding and after C. The full guarantee is X, the left is Y, and common tails yield only the empty word. Linear size for fixed m. Even productive cuts a linear distance from each end suffice. Independent Sol review supplied this strengthening. Pad all inputs with the same long prefix P and suffix S over existing tokens, shifting cuts by |P|. Shared outer words factor out of intersections by greedily peeling longest fitting prefix then suffix from each demand. A witness w in X outside Y persists as P w S since full use of the outer lengths still leaves w in the middle.

## Existence without a proposed cut

Use fresh d,c. Place d after the first encoding, before the second, after any remaining encoding, then append c to each. Last trace is d C c A. A demand containing d has no encoded letters because of the opposite placements. Without d the first q traces allow c only at the end. Before c the last trace restricts encoded words to C. Omitting c allows A. Thus exactly

    D = (X ∪ {d}) ∪ (Y ∪ {d}) {c}.

If X=Y this splits before c. Otherwise suppose a nontrivial factorization exists. The maximal word dc must use both factors, since either factor alone could extend it using the other. Thus d belongs to the left and c to the right. The only possible nonempty right word is c because it must follow d. Any w in X outside Y has no c, so it belongs on the left, forcing wc into D, impossible. By the latest greedy finish lifting argument of 54, algebraic and physical existence agree. This extension was derived separately after the fixed-cut review.

## Checks

Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI MCP 2bb27f6, Delta 587a8c9d98a929db2f9a15427cbf1bb5c1e3c6db59e9c82b57853c2420137b5b. With PYTHONPATH pointing to Slot research/delta-algebra run python3.13 -B on barrier.py and compare results.txt. Ordered binary pairs through length four and triples through three, thresholds through minimum length plus one. 4,336 instances, 11,836 thresholds, 37,520 projections, 252,390 marked and 1,376,821 padded common words. Direct language checks and automaton factorization agreed. Seed 580 added 300 instances with two through four positive traces and length up to twelve using exact source powersets and the marked factor test. In total 13,541 tests, 8,106 splits, 145,279 cursor states. No timing claim. Next match this exponent for constructing every legal cut and complete factor sequence.

Evidence manifest SHA-256 7809a0bf8437c0f2de03ead1e5856b17962367f906211b8a9d795e8fd03e900b.
