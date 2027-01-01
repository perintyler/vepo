# The sharp two-round verification law

Saved c8fb2c268c39350d68144470902b1b88f8ea9a3c5cee12e3185429b841573520, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence be1d82b2047e8a4c1d59c8d0a1bd010fee67c1f3f592f1bfe30b312d65348f8d. There are n independent groups of three sites with known change counts one or two. Normalize to unique minority indicators. Every arrangement is possible. Choose a first batch of direct site reads and XORs of disjoint pairs of sites. The direct reads need not be disjoint from pairs. After seeing the answers choose a simultaneous second batch, even allowing arbitrary binary affine functions of the entire state. Charge one per answer. For exact deterministic recovery the optimal worst-case total over designs and policies is

    ceil(5n/3).

The F462 triangle construction plus direct reads on leftover groups attains it. A fixed menu can cost more. The one-batch lower bound of 2n applies even with arbitrary affine questions. Thus the first opportunity for feedback cuts exactly floor(n/3) answers. Counts are already known, outcomes are stable, and an XOR must be available at unit price. This is a worst-case verification law with representative observations. It does not claim a runtime speedup.

## Product argument

Within-group XORs are complemented direct reads. The first cross-group pairs give a loopless subcubic multigraph with distinct incident sites. Consider one connected component of size v=3k+r and h first questions, including direct reads. We will force one transcript with remaining set S and find a set C such that

    C+C ⊆ S+S,        h+log₂ |C| ≥ 5v/3.

All sums here are bitwise XOR. C can be S. Independently force such a transcript per component. The final affine map is injective on the product of residual sets. It must therefore be injective on the product of the C as well, because any nonzero colliding difference would also occur in the original product. This avoids rounding costs separately when the second batch can connect all components. Sol dimension463 checked this replacement step. Summing and rounding once proves the claim.

## Only a few tree patterns can lose information

Pick a spanning tree. Force all its replies to zero. Let W count surviving assignments. If W≥2^(1+2v/3), each other fixed first question can be answered to keep at least half, proving the component claim with C=S. This works if any spanning tree clears the threshold. Call a tree below the threshold small here.

Use the rooted messages of F461. On any side of a cut edge, counts (a,b) for marking or not marking the endpoint have a/b in [1/2,1]. For side size 3j+s their scores a+λb dominate those of 4^j times (1,1), (1,2), (2,3) at s=0,1,2 for every 1≤λ≤2. A missing branch has size zero. These lower templates can be substituted in a join by the score rule from F461. Across an edge the scalar is the dot product of the messages. At a vertex sum the three products marking exactly one incident slot and leaving the other two unmarked, so each coefficient ratio used to compare one branch is the sum of the other two marked/unmarked ratios. For edge closure it is the inverse ratio of the other side.

By F461 a small tree has r=1 or 2. Label vertices by their three branch sizes modulo three, padded by zeros and sorted.

* At r=1 an edge separating residues 2 and 2 gives W≥13·4^(k−1), already above threshold. Therefore only residues 0 and 1 occur in branches. The labels are O=000 or Z=111 by the sum rule. All edges join O and Z. There are k vertices Z, each of degree three.
* At r=2 the possible labels are O=001, Z=112 and 022. The last gives W≥21·4^(k−1), above threshold. An edge joining two Z would split 1 and 1 since side residues must sum to 2. The remaining branches on each side have residues 1 and 2. Combining their templates gives (6,7) on each side before scaling, hence W≥85·4^(k−2), also above threshold. Thus Z are independent. If there are z of them, each has one branch of residue 2 and two of residue 1. The first goes to O with reverse residue 0 and the others to O with reverse residue 1. The remaining O ports of residue 1 must pair among themselves. There are (v−3z)/2 such edges. Counting all edges gives 3z+(v−3z)/2=v−1, so z=k and there is exactly one OO edge.

## Extra questions in the first batch

In a small tree every edge to a branch of residue 0 has marked/unmarked ratio one on that branch. To verify, its root is Z with remaining branches of residues 1 and 1. Their roots are O with two remaining branches of residue zero, giving ratio 1/2 by induction from empty branches. Thus at an O all three weights are equal for r=1. For r=2 they are proportional to 1,1,x with 1/2≤x≤1, using the two zero branches. Every site at O is marked with probability at most 2/5 in the uniform surviving family. Every site at Z is paired to one at O and has the same value. Consequently a direct first query permits retaining at least 3/5 of W. The gain of 6/5 over halving covers the F461 shortfall in both residues. Any further fixed answers can be chosen by halving.

Suppose every spanning tree is small and there is an extra pair edge. Extend a cycle to a spanning unicyclic graph. Let w_i denote modulo three the size of the attached tree at cycle vertex i, including that vertex. Removing an incident cycle edge leaves the vertex of degree at most two, hence O. At r=1 this forces w_i=1 at every vertex. The attached branch has residue zero, so each cycle vertex must remain O under every deletion. Adjacent O are impossible.

At r=2 this forces w_i=1 or 2. For a cycle of length at least three a vertex with w_i=1 is always O because of its attached zero branch. Make it second along the broken cycle. Its predecessor must have weight 1 as well. Propagate to conclude either all are 1 or all are 2. In the first case the length is at least five by the total residue, with a forbidden preceding branch of residue 2 at the third O. In the second case the length is at least four, and the second and third vertices are both Z. Their attached branches have residue 1, their preceding branches have residues 2 and 1 respectively, and neither can be O. This contradicts independence. Sol cycles463 audited this step.

Thus only parallel copies of the unique OO edge remain possible. At that edge each endpoint has two other slots with weights equal by the zero-branch rule. The edge is marked at both ends with probability 1/5. Otherwise the two ends independently select one of their two other slots uniformly. The extra XOR is therefore zero with probability 3/5. Again the count suffices.

## A large set of realizable differences

Only a small tree with no extra first questions remains. Match all Z to distinct O while also covering every O of degree three. [Hall's theorem](https://doi.org/10.1112/jlms/s1-10.37.26) applies from the Z side by degree counting. From any t full O there are at least 3t−2 edges to Z, so at least t distinct neighbors, giving a matching covering these O. Start with this second matching and augment until all Z are covered. Augmenting preserves every previously covered vertex. The matching has k edges.

Take differences with even sum in every group and equal bits across each tree edge. This space has dimension at least 3v−v−(v−1)=v+1. On each matched edge, equate one chosen other bit of its first endpoint with one chosen other bit of its second. These k equations leave a subspace C of dimension at least v+1−k. If the matched bit flips both endpoints are active. If it stays fixed the other two bits of each endpoint flip together or stay fixed together, so the additional equation synchronizes activity.

Every vector of C is achievable as a difference. At each active vertex exactly two sites flip. Those slots link into paths since the underlying graph is a tree. In one state mark alternating sites along each path, enforcing opposite values at each group and identical values on the two ends of each tree edge. In the other state interchange marked and unmarked on those paths. Leave nonflipping sites at active vertices unmarked. At inactive matched vertices mark the matching edge, possible by synchronized activity. Every unmatched inactive vertex has a private site to mark. All other bits are zero. This realizes the difference with one mark per group and all tree XORs zero. Now h=v−1 so h+dim C≥2v−k, proving the remaining case.

## Scope and evidence

The question model specializes [binary linear sketching](https://d-nb.info/1365737594/34#page=7) to a restricted first batch and a product source. The proof combines the F461 tree bounds with matching and the second-batch difference obstruction. The prediction of only a finite exclusion range was too weak. The argument needs one fixed final map after the first transcript. It does not yet cover arbitrary feedback depth.

Python3.13.12 -B trees.py and offline.py reproduce trees.txt and first.txt. Rooted subcubic shapes through 13 groups, including duplicates of unrooted shapes. Exact integer threshold comparisons, site marginals, single-edge additions with every fundamental exchange and matching searches on small trees. All constructed subspace vectors were checked against all surviving differences through size eight, including 128 vectors on each eight-group fixture. 166030 units including replay. Inference unknown. Next isolate what deeper adaptive policies can exploit that two rounds cannot.
