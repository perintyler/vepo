# Coherence changes the computational class of joint diagnosis

Saved 3c56c1d4c66826263092a691c8ba364d1fdc89bf4af550ee202db82ff67d7fd5, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 76b58de147169db0bab4e6f79f1e1343ae317a475df0dbd33ae10ea70e5afc29.

Given all pairwise comparisons on n≥2 ordered snapshots, each a bit vector across paths, seek at most f endpoint deletions so every path on retained comparisons admits one change somewhere in the original order. The changes can coincide or differ. The empty retained set is consistent.

## Local obstructions and algorithm

For each retained triple i<j<k require D(i,j)+D(j,k)=D(i,k) in ordinary componentwise integers. For the two original extremes, if both retained, require an all-one comparison. These conditions are necessary and sufficient. Take a the first retained snapshot. Relative to it each vector D(a,j) must grow by inclusion with j and differences must reproduce each comparison. This follows from just the triples starting at a. For a coordinate that never becomes one, place the transition outside the retained span. The extreme check makes this possible. Three mutually different pair flags all equal to one on one binary label form an impossible triple though each pair can be possible.

Thus try each a≤f with zero-based indices and delete everything before a. If a=0 and the extreme comparison fails, force deletion of the last snapshot. On remaining vertices after a join j,k whenever the anchored triple fails on any coordinate. It remains to solve [vertex cover](https://www.sciencedirect.com/science/article/pii/S0304397510003609/pdf) at the residual budget. Even branching at the two ends of any uncovered edge gives O(2^f poly(input)) summed over anchors. An arbitrary partial panel lacks this triple certificate. For example adjacent comparisons all equal on every transition are collectively impossible but become consistent after omitting any one comparison.

## Hardness and tractable contrast

NP-complete even for one path. Given a graph and budget k≤|V|, place k+1 left anchors, its vertices, and one final snapshot. The final snapshot differs from all others. Left anchors agree with one another and all vertices. Two vertices differ iff adjacent. After k deletions a left anchor survives so both ends of any surviving edge would give an invalid triple. Conversely deleting a vertex cover of size ≤k allows a change just before the final snapshot. The reduction preserves k. Membership follows by checking a proposed deletion. Sol independently found the reduction with multiple final anchors.

If every reported comparison is obtained from a consistent per-snapshot bit vector, even if stale, the anchored graph only encodes inclusion failures among the vectors relative to the anchor. A longest ordered chain for each anchor solves the problem by dynamic programming in polynomial time. With absolute labels and known direction one simply chooses an ordered subsequence of nested sets respecting any included extreme values. The richer arbitrary comparison failure model is expensive in a way that purely stale observations need not be.

Python3.13.12 -B offline.py checks all one-path comparison patterns and deletion sets at n=3..5 against direct cut feasibility, triple tests and anchored conflicts. It checks intersections on all four-site pairs of paths. 1086752 inclusive units. Inference unknown. Next seek compact panels that retain useful joint diagnosis even without the complete comparison graph.
