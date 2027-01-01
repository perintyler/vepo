# Independent chains cannot share rounding losses at two waves

Saved 70378de89d70d267a8677b21f20114e53df920a2ed4c8eaa97b4283b6ac1ff5a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 81b78061a3676757a8b19c9d7c5172dd982a1f8a52bcdc9b9ac4fb500bea103e.

Chain h has m_h b ordered pairs of raw bits. Flag any A_i=B_j=1 with i≥j within one chain. No replication, capacity b per page, two exact deterministic batches, arbitrary common layout. The optimal worst reads are

    ∑_h (m_h + ceil(m_h/3)).

In particular two chains of eight with capacity two need twelve. F551 on the combined matching gives eleven. Sol independently recovered the pooled bound and noted that even the basic demand complex fails matroid exchange. The separate integer roundings survive because the choice of which response to force can be made after allocating representatives of shared pages. This applies the [topological Hall criterion](https://arxiv.org/pdf/2511.04863) of F548 with added copies of each site. No priority claim.

## Three possible demands

Fix the first batch. In the unread bits of each chain distinguish private sites P_A,P_B, whose diagonal partner was bought, and central sites C_A,C_B whose partner is unread. These labels refer to purchase status alone. Each chain can independently require all remaining A, all remaining B, or both central sets in the last wave. To require A return ones on every first B of that chain and zeros on first A. Each remaining A can pair with a known B or an unread matching B. Setting other unknowns to zero and supplying that partner when needed shows relevance. The reverse gives the second choice, all zeros the third. No first answer used here already contains a hazard. Other chains may always be completed with zeros.

Let m=m_h and L=floor(2m/3)=2k+δ with k=floor(m/3) and δ one when m is 2 modulo 3 and zero otherwise. We construct a complex of allowable representatives of pages. Every face has a response forcing the pages represented by all but at most L of the chain's representatives. The construction allows extra vertices labeled by the same page as an existing bit.

## Three-demand construction

If |P_A|+|P_B|≤(L+1)b, use the union of three simplices with vertex sets all unread A, all unread B, and both central sets. A face thus belongs to a single feasible demand. Join this complex with the following discrete factors, each offering a choice of at most one copied bit from its specified pool, retaining its page label.

* k factors per side with all its unread sites.
* k additional factors per side restricted to its central sites.
* δ factors with any unread site.

Ignore empty factors. When forcing A or B, only copies on the opposite side can be lost, at most 2k+δ. When forcing the two central sets, only the two unrestricted groups of k and the δ extra copies can be lost. Hence every face satisfies the omission guarantee.

Take any subset of page colors. Write w for the number of its original unread bits of this chain. When w>0 the induced base union is contractible if only one side occurs, or if both sides have central sites present. In the latter case the three simplices glue along a path of nonempty simplices with contractible intersections. Otherwise it is two disjoint simplices, contributing a zero-sphere up to homotopy. In that case both sides occur. With neither central type present, w≤(L+1)b, and 2k+δ discrete factors are available. With exactly one central type, w≤mb because at most one endpoint per diagonal is present, and 3k+δ factors are available. Since 3k+δ+1≥m, in either case the joined complex has vanishing reduced homology below degree ceil(w/b)−1. This uses the F548 join argument. Single-point factors can only help.

## Two-demand construction

If the private count exceeds (L+1)b, drop the central demand and use just the two side simplices. Add L discrete copy factors per side on all unread sites of that side. Either chosen demand omits at most L representatives. For two sides present this gives 2L discrete factors besides the zero-sphere. There are at most 2mb−|P_A|−|P_B| unread bits, bounded by (2L+1)b since 2m≤3L+2. The same homology conclusion follows.

## Assembly and check

Join these complexes across chains. Include the simplex on all first purchases, which are forced anyway. For p pages of total slack U=pb−2b∑m_h, add U/b more discrete factors offering one representative of any page, with no purchase guarantee. In a family of i page colors, at least ib−U original bits occur. If any first purchase occurs the induced join is contractible. Otherwise the nonempty chain factors above and slack factors give vanishing below degree i−1. The Hall criterion therefore gives one representative of every page. Select the indicated simultaneous demands. They force at least p−U/b−∑L pages, as claimed. Separate F551 layouts attain equality.

Python3.13.12 -B offline.py reproduces first.txt, 1147560 presummed units inclusive. Check the local inequalities over 28412 status counts and all type subsets, all first choices on 525 full or one-extra-page pair layouts of eight bits, and 40 specified interleaving trials with 32 choices each on two length-eight chains. The latter trials need not be distinct. Inference unknown. Next extend the argument to longer feedback paths or isolate where the direct sum fails.
