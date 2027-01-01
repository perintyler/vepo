# An exact composition rule for bounded windows

Saved 77d9f14623a274940e42971d413a6298cd9035b1aabfc4300c09a58939fda1af, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4ede57b1f69bfecfda6653bc67d495a112d34ad3b4783c0d390cabc9ff783e55.

Fix an ordered version axis. Every membership query on a contiguous window of ≤L positions is available. This is an idealized catalogue of bounded-lived observations. In contrast to F598, neither individual changes nor the available tests can be redesigned. [Cicalese, Damaschke and Vaccaro](https://research.chalmers.se/en/publication/5101) already studied staged interval queries including bounded lengths. I treat the homogeneous rule as an independent derivation in the fixed per-wave budget form, without a novelty claim.

If a suffix of waves distinguishes C positions, prepend b≥1 simultaneous tests. Put t=min(C,L), a=min(C,L−t), e=min(C,L−t−a). The new capacity is exactly

    C + bt + floor(b/2)a + floor((b−1)/2)e.

Start from C=1 and iterate backwards. Compression of any ordered subset into ranks turns windows into windows no longer than the originals, so each answer pattern class can contain at most C positions. For attainment place consecutive singleton blocks of size t, alternating overlaps of size a,e,a,e,... between them. Each test covers its singleton and adjacent overlaps. Put C empty answers at one end. All nonempty classes are contiguous and each has size ≤C, so suffix designs translate directly, truncating at the class boundary. With b=3, L=2, C=1, five positions are attainable whereas the simple alphabet and all-miss bounds allow six.

For the upper ignore the at most C empty answers. Covered positions are at most bL and at most (2b−1)C by the endpoint count. Suppose L>C. Use Sol's greedy proof. At the first point of depth at least two outside previously selected intervals, select the interval reaching farthest to the right among those containing it. Every interval there ends before the next witness, so successive witness groups use disjoint sets of at least two intervals. After at most h=floor(b/2) selections only singleton patterns remain outside their union. This gives bC+h(L−C). When b=2h, if all h steps are used, each group has size two. After h−1 steps the only possible remaining nonsingleton pattern is the last pair, since previously counted intervals have ended by the last witness. If fewer steps suffice there is no extra pair. Thus also bC+(h−1)(L−C)+C. The minimum of the applicable bounds matches the layout.

Python3.13.12 -B offline.py checks 420 layouts and rules out one additional position by exhaustive search for 31 small settings. Repeating tests cannot increase distinguishability, so distinct intervals suffice there. 419926 inclusive units. Inference unknown. Next determine whether the same simple path construction survives heterogeneous length budgets.
