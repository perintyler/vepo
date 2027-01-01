# Redundant checks can destroy parallel discoverability

In F261 a query specifies any proposed prefix set S of an unknown alternating word on two known groups of n actions. Now a failure names one violated precedence x before y with x outside S and y inside. The checker may choose any such stored edge. Even a deterministic tie rule unknown to the investigator is allowed. Compare three implementations of exactly the same passing schedules.

* Store adjacent precedences only. Testing each singleton in one batch identifies its unique predecessor or the first action. The deterministic order of work is Θ(n), even allowing feedback, since there are (n!)² words and O(n²) possible replies per query.
* Add just the edges three positions apart. Every stored edge still has opposite groups at its ends, hence requires just a ternary checkpoint rule. Now deterministic one-batch discovery needs Θ(binom(2n,n)) queries.
* Store every opposite-group precedence. The same exponential bound holds. All three implementations admit O(n log n) adaptive query algorithms.

This separates query complexity from the entire geometry of legal orders, including their connected components. The checker contract on **failed** orders matters. These results apply to named violations with arbitrary choice. A checker guaranteeing a canonical immediate predecessor on singleton tests defeats the exponential example.

## Why the one-batch bound survives extra feedback

Fix consecutive A actions in the A subsequence, positions 2i−1 and 2i+1. Compare the word and its transposition of these two symbols. If all proposed queries have at least one common reply for these two systems, the checker can answer them identically. Choose common replies consistently for repeated queries. A route determines the word by F261, so some query needs disjoint reply sets.

In such a query the three positions 2i−1 through 2i+1 must be partially selected. All other adjacent edges are common or are the two edges at the boundaries of this triple, where the unchanged B endpoint has both alternative A neighbors available via distances one and three. A nonprefix always violates some adjacent edge. No common edge can be violated. This proves the partial selection requirement, also excluding a common pass.

Every position through 2i−3 must be selected. A selected A in the triple forces the preceding B by common edges, and a selected middle B forces the preceding external A by distance three. Earlier positions follow by the common chain. Dually, every position from 2i+3 onward must be absent. Omit nonexistent positions. Thus for a fixed i there are at most 32 possible position patterns, concentrated in five positions.

Take a uniform word. For each position pattern with a selected A count and b selected B count, a prescribed query has probability at most 1/(binom(n,a) binom(n,b)) of realizing it, by independent relabelings. For |i−n/2|≤√n and large n, both a,b differ from n/2 by O(√n). Each denominator is Ω(4^n/n) by Stirling. Moreover a fixed query size works for only O(1) indices i by the localization. Summing over Θ(√n) central i, the expected number of exchanges separated by one query is O(n/4^n). Every exchange must be separated, giving Ω(4^n/√n). F261's one-bit odd-layer strategy supplies the matching upper bound. More redundant edges can preserve identical replies. Different static policies that give more precise feedback are outside this lower bound.

## Adaptive upper bound

Keep the poset of learned inequalities, ignoring the alternating promise in this calculation. A positive response orders the whole proposed prefix before its complement. Rank the elements by their mean position in a uniform linear extension. Query a prefix of this ranking of any size at which the prefix set is still undetermined. At most 2n−1 positive replies can occur. If all sets are determined the word is unique.

Each failure retains at most a 1−1/e fraction of the extensions. Place continuous coordinates in the unit cube subject to the known inequalities. Every linear extension corresponds to an equal-volume simplex. Its conditional mean coordinates are proportional to positions with factor 1/(2n+1), as seen by symmetry of the consecutive gaps including the exterior. The half-space ordering an included element before an excluded one therefore contains the centroid. By [Grünbaum's convex-body theorem](https://msp.org/pjm/1960/10-4/pjm-v10-n4-p18-s.pdf) it occupies at least 1/e of the volume. The reported violation removes that half-space up to a null boundary. This yields O(log((2n)!)) failures. Computing exact mean ranks can require substantial local work.

The good-order method is from [Bei, Chen and Zhang, On the Complexity of Trial and Error](https://www3.ntu.edu.sg/home/xhbei/papers/trial.pdf). Their sorting oracle receives an entire permutation and can refute any inverted pair. Here only a single cut can be tested. The upper bound adapts by separately charging positive cuts. Their balanced-pair lower bound cannot be assumed since that pair might lie on one side.

## Failed lower-bound attempts

Sol explain265 proposed investigating whether a uniform extension always gives some reply constant mass. This fails on a chain of length m and r=floor(m^(2/3)) isolated actions, with S the first r of the chain. A specified isolated action precedes any specified member of S with probability at most r/(m+1), yet the chance that no isolated action precedes the r-th is at most (m/(m+r))^r. All individual replies become rare. If pivots were already sorted, a sweep could assign other actions to their pivot intervals in linear queries. Recursively sorting a sample this way implicitly assumes queries restricted to a suborder. The original oracle allows interference by all other actions.

The proposed binary-domain adversary also failed. An ordered child subtree may itself contain both colors of a proposed cut. Its incomparable ancestor then cannot necessarily be moved before a selected child label with only the prescribed three bit assignments. The first script stops on that assertion at four symbols. No matching adaptive lower bound beyond Ω(n) is claimed.

## Record

Python 3.13 -B domain.py reproduces the tree assertion. Python 3.13 -B other.py checks the centroid algorithm on ordinary permutations across every reachable reply through size four and the largest remaining branch through eight. These are algorithm checks, not minimax values. It also checks the disjoint-answer localization under all opposite-group edges. The first sparse.py slice had an indentation error before evaluation. Python 3.13 -B narrower.py is the repaired control for distance one and three. Both separator runs checked every subset for each consecutive A exchange in a canonical word through n=6, sufficient by relabeling. They gave seven separating sets at the first exchange and eight at later ones. Combined structural charges ≤28506+74929+25488, with the first term the tree reservation. Failures include path-dependent tracebacks. Inference unknown. Saved 619b4c9b016a58ef3178e3ad4b772585b9538b9fd22da899f97c273e2e8a903a, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest edadb8487a1b70f6606f7d5f023e681c678f761d9bdc2c03f9736f2ee0ddec46.

Next ask how many adaptive checks suffice under distance-three redundancy. Is bounded diagnostic distance enough for a linear strategy?
