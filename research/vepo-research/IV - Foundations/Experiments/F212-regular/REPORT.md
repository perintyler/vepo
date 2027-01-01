# Complete blocks maximize worst-case verification work under regular coverage

In F211 suppose the protected support G is d-regular on n+n vertices, 1≤d≤n. Protection means at least one incident upper bound has an honest witness in every admissible failure. The other n²−nd cells are mandatory. Let b be the number of rows outside components isomorphic to the complete K_(d,d). Then optimal worst-case deterministic work W satisfies

    W ≤ n²−nd+n+n(d−1)/2 − b/(4d).

If d divides n, the worst layouts are precisely disjoint unions of complete d by d blocks. Every row in a different component contributes to the strict gap. This is a result about observation work. Consecutive adaptive choices can require additional feedback depth.

## Scan argument

For finding a hidden perfect matching in a residual bipartite graph with m edges and s vertices per side, use the potential (m−s)/2 for the number of misses. In one component scan a minimum-degree vertex of degree k, from either side. Stop at a hit, or infer the last possibility. Remove both matched endpoints. The number of misses is at most k−1 and the potential drops by (k+l−2)/2 where l≥k was the partner degree. Keep all edges between surviving endpoints even when some can already be excluded.

In an irregular connected component select a minimum-degree vertex adjacent to a higher-degree vertex, possible by connectivity. Put such a neighbor last. If the scan stops earlier then misses are at most k−2. Otherwise l≥k+1. Thus an irregular step saves at least half a unit. In a noncomplete regular connected component a single matched-pair removal creates an irregular component. Otherwise all neighbors of the removed pair which just lost a degree would only see each other. There are k−1 on each side so they would have to form a complete block which, reunited with the removed pair, was a whole original component. Sol regular_support independently supplied these two arguments.

## Stability under earlier free-cell hits

Fix any extendible set of h hits in the mandatory cells and delete their endpoints. Use the scan strategy on the rest. Whenever a noncomplete regular connected component is scanned follow immediately with a scan of a resulting irregular component. Once any connected component is complete, set it aside and finish it separately. Let I and R be the numbers of irregular and noncomplete regular scans. Then R≤I.

Let p count the rows in set-aside complete components that belonged to originally noncomplete components. Each such terminal component has side strictly less than d, since otherwise it was isolated even in G. Every one of its rows has lost a neighbor, which is a column removed among the h hits or the I+R scans. No edge joined it to any different set-aside component, since at the time of the first set-aside both were still present. Consequently p≤d(h+I+R), and

    b≤p+h+I+R≤(d+1)(h+2I).

A slightly sharper count gives the claimed constant. Restrict to originally noncomplete components. Write h'≤h for their initially removed columns and h''≤h for their initially removed rows. Among scan-removed columns every one has lost at least its scanned partner row, which cannot belong to p. So p≤d h'+(d−1)(I+R) and

    b ≤ (d+1)h+2d I.

Here h' and h'' may differ since a mandatory hit can link components. This does not affect the count.

At most n−h hits still require confirmation. Initial residual potential is at most (n−h)(d−1)/2. Thus relative to the displayed upper bound without the b term we save at least h(d+1)/2+I/2 ≥ b/(4d). F211's general reduction handles invalid inputs. On a union of complete blocks choose no mandatory hits and use the [complete matching adversary](https://arxiv.org/abs/2507.03151) independently in each block. This forces n(d−1)/2 misses as well as all confirmations. This proves the upper extremum and its stability.

## A change at degree three

For d=2, a single cycle needs only one miss. For every fixed d≥3 even the best layout requires Ω_d(n) misses on some valid input with no mandatory hits. Indeed, by [Schrijver's permanent bound](https://doi.org/10.1006/jctb.1997.1798), G has at least

    ((d−1)^(d−1) / d^(d−2))^n

perfect matchings. The base is greater than one for d≥3. If worst misses are t, append all unasked true positions to each identifying transcript, suppress repetitions and pad with zero answers to t misses. The extended transcripts before padding form a prefix-free family, have exactly n hits and can be distinguished among at most binom(n+t,t) strings. Thus t cannot be sublinear. This lower bound counts obligatory observed positives separately from the uncertainty of locating them.

## Finite comparison

Run Python 3.13 -B regular.py and reduced.py. They directly compute the exact F211 game on every regular support through n=6 for 1≤d≤min(3,n), up to row or both row and column permutations. Check the stability, equality and counting inequalities. The first program reached its 395000 state guard during n=6,d=3. The second fixes a first row by column symmetry, prunes infeasible column degrees and retains only one representative of each remaining orbit. It completed that case in 16857 counted states. Of seven orbits one is two complete blocks, requiring six misses, and the other six require four. This gives 30 versus 28 total observations. At side five degree three even the two connected orbits have different costs. Inference unknown.

Saved 83130c1b2ce38f1e545caccbaa0408715c72f8a213b2b232a7a4b7a8735146b8, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 5de1fc79baaea3a677b586f5aaae321aab05eb72b320bfa759f1d9d865e8e8c2.

Next investigate how to attain the work bound while keeping feedback depth small. Can one predict the cost of insulating repeated witnesses from joint failures?
