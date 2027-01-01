# A sharp residue correction to the worst first transcript

Saved 6b86ffcdbaa51e2f7e6e84919d50ef0cf2e6052afebc97fd15d5ce75c8d02dce, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 6d105d5821917708a2661ba312231c4b0c5822080dcd18a148da8e555bba8979. First ask e fixed pair XORs between n independent ternary groups, different incident sites per group. Each group has exactly one marked site. If the query graph is connected and n=3k+r, r=0,1,2, the largest answer class has size at least

    2^(n−1−e) · 4^k · (2,3,5)[r].

For n=1 this is direct. Each query beyond a spanning tree can at most halve the largest class, so consider a tree. The method is a two-state tree recursion, related to [matching counts](https://eac.cs.tu-dortmund.de/storages/eac-cs/r/summerschool-2022/Regts-Patel_Part-1.pdf). The optimization over simultaneous answer vectors and the residue bound are the present claims. The [linear sketching](https://d-nb.info/1365737594/34#page=7) distinction between committing and adapting is important here.

## Proof

Root the tree at a leaf. For a subtree with one incident parent edge, track a pair counting assignments with its parent-facing site marked or unmarked, given one fixed transcript below. One may swap the coordinates when choosing the parent XOR. Empty branches are private sites, represented by (1,1). For input pairs (a,b),(c,d) the new pair is (bd,ad+bc). Work in the downward convex hull of all messages and their swaps. This operation is monotone and bilinear, so the hull rule is valid by expanding independent convex combinations. The final scalar maximum is unchanged by convexification.

For a subtree of size 3j+s the hull contains 4^j times (1,1), (1,2) or (2,3) for s=0,1,2. For child residues 00,01,02,11,12,22 in sorted order the respective outputs before scaling are (1,2), (2,3), (3,5), (4,4), (4,8), (9,12), swapping the second child input for 12. Average (3,5) with its swap. These give the target including the carry factor four. At the leaf root, close the other n−1 vertices with weights 1 and 2. The linear score yields exactly the asserted lower bound.

## Failure family and consequence

Sol branch460 constructed a spine of k degree-three centers separated by single vertices of degree two, filling spare sites at centers with pendant leaves. It has n=3k+1. At k=1 direct counting gives 12. At k≥2, write B(x,y)=(x+y,x) for a separator, A(x,y)=(x+2y,2x) or C(x,y)=(2x+y,x) for an internal center with pendant leaf. These follow by summing the one possible mark position with pendant weights 1 and 2. End pairs are (4,4), (5,2), (4,1) and swaps. Let R be the nonnegative region x≤2, y≤3/2, x+y≤3. B sends any end into 4R. Multiplying by a center then B with optional swaps before the center and before B sends R into 4R by checking its two maximal vertices. Every end has dot product at most 12 on R. Hence the largest class has size at most 12·4^(k−1), attained by all zeros since B(4,4)=4(2,1) and BA(2,1)=4(2,1). Thus 2^e times largest probability equals (32/27)^k, short of the conjectured (32/27)^(n/3).

Nevertheless e plus the ceiling binary log of the largest class is at least ceil(5n/3) in all three residues. This proves a two-round lower bound when the first query graph is connected, even if extra direct first queries are included, since each extra question loses at most one bit from the largest class. Disconnected components require a separate argument before rounding. No adaptive lower bound follows if pair questions forming the tree are chosen after observing answers.

## Computation

Python3.13.12 -B offline.py reproduces first.txt using all rooted subcubic tree shapes attached to a leaf through n=16, possibly duplicating unrooted shapes. Minima match the formula. Additional path and decorated spine controls. Replay sorted.py for sorted.txt verifying both finite certificates. See CORRECTION.md for two initial failed checks and column interpretation. 434604 units reserved incl replay, inference unknown. Next test whether simultaneous second queries across components can exploit residue losses.
