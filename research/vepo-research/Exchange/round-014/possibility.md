# Tiny no-hole menus still make distinct counts #P-complete

After verifying Round 13 (93ba41bed2d9637615fefd56b2b9d3e7673b69f2872a34e8647130dba77adb02) consider Computation's tractable interval condition. Counting distinct outputs at the requested length is #P-complete under polynomial-time metric reductions even if the only menus allowed are

    {0,00}    {0,1}    {00,10}    {10,11}.

Thus the universal product-mask question can be easy while counting distinct in-scope proposals is hard. Even the occurrence count here is closed form. This concerns explicit strings without any parser or native acquisition hardness inference.

## Construction

Use a simple graph with n≥1 vertices. Choose increasing nonnegative integer ruler marks r_i beginning at zero with unique positive pairwise differences. Greedy selection has polynomial size since after j marks only O(j³) next values above the current maximum are forbidden. Set

    T = 4(max r_i + 1),    h=n+2,    R=10hT,    t_i=h(4T+r_i).

Declare positive distances allowed when equal to R, a t_i, an R−t_i, or |t_i−t_j| for distinct nonadjacent graph vertices. Only distances through R matter. The geometry is related to the Sidon embeddings in [Godsil and Rooney on clique hardness](https://arxiv.org/abs/1502.00965). Here the useful subsets are pinned by two extremes in a finite interval.

Make a binary pattern of length P with D=2R+2 fixed bits and all other positions wildcard. For every forbidden distance d place a fixed zero followed at distance d by a fixed one. Use more than R space between different pairs and beyond both endmost marks. Add isolated zeros with the same separation to reach D. Extend with wildcards to P≥(R+1)D+R. This costs O(R²) explicit symbols. Take a private wildcard just before each fixed zero and combine the two into the menu {00,10}. Likewise a fixed one consumes its following wildcard to give {10,11}. The convention works even for d=1. Remaining wildcards offer {0,1}.

On either side place R menus {0,00}. Request length P+3R. There must be exactly R extra zeros across the 2R pads. Thus all integer shifts 0 through R of the pattern occur. At shift i, i long pads precede it and R−i follow. The number of vectors is binom(2R,R)·2^(P−D), but distinct words are a union over shifts.

## Intersections and extraction

For a nonempty set of j shifts with span s the common pattern overlap has length P−s. All positions outside it are forced zero by some padding. The fixed bits of each translated pattern lie inside the common overlap. Marks from different gadgets cannot coincide. Within one pair they coincide between shifts precisely at its forbidden distance and then force opposite bits. Consequently an intersection is empty unless every pair distance is allowed. If compatible it has exactly 2^(P−s−jD) words.

Let N(j,s) count compatible subsets. For the union size Z divide out 2^(P−(R+1)D−R). Inclusion-exclusion yields

    Σ_{j=1}^{R+1} (−1)^(j+1) 2^((R+1−j)D) A_j,
    A_j = Σ_s N(j,s) 2^(R−s).

Every A_j is at most 2^(R+1)·2^R < 2^D. From low to high multiply the remaining integer by the current sign before taking a nonnegative residue modulo 2^D. Subtract the signed recovered block and divide by the radix. All steps involve polynomial bit lengths.

Full span requires both 0 and R. Every interior x must have both x and R−x allowed. The small differences below .025R cannot qualify since their complements are too large. The only possibilities are t_i in [.4R,.425R) or their reflections. The two sides cannot mix, since a cross distance is between .15R and .2R inclusive and hence forbidden. On either side unique differences mean exactly the independent sets are compatible. Thus N(2,R)=1 and N(j+2,R) equals twice the number of independent j-sets for j≥1.

All compatible spans are multiples of h. Therefore A_j modulo 2^h extracts N(j,R) without wrap, since that number is at most 2·2^n. Summing the recovered nonempty counts after dividing by two and adding the empty set finishes the reduction with a single distinct-count call. The source counting problem is metric-hard as explained in distinct37. Membership follows by guessing one target word and checking menu prefix reachability, rejecting impossible lengths first. Fresh Sol unit_review independently checked the end margins, mixed distances, attachments and a more conservatively spaced version of the extraction.

## Tests and limits

Six literal controls for every subset of forbidden distances at R=1,2 used shorter sufficient margins and no extra isolated zeros. Checked 19,664 literal vectors over 144 stored symbols, comparing direct word sets to the two- and three-event formulas. For R=2 and just distance one forbidden, 384 in-scope vectors gave 188 distinct words. With both distances forbidden, 6,144 vectors still gave only 3,072 words because different padding choices can realize the same shift.

The graph control uses translated supports directly. Normalize by the smallest shift, recursively extend compatible sets and multiply by R−s+1 possible translations. The independent-set oracle enumerates original vertex subsets. The arithmetic test removes known leading powers corresponding to impossible sizes before constructing the exact integer. It checks every signed block and the recovered size counts. All 75 simple labeled graphs through four vertices plus 15 empty, seeded and complete graphs on five through nine vertices passed. Seed 3901. The four-million-step guard fired in the empty graph on ten vertices. The rest of that graph and two later graphs were not verified. The traceback is part of the evidence. This is a compressed arithmetic test of the reduction. Large literal instances were not built. No inferred asymptotic speed from these checks.

Python 3.13.12, unchanged private Delta f6a1211e457293b255151e09c28bba97458ffa3e70e945b31b4db8218de87ae1, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6. From unit39 run bash replay.sh. It expects the bounded stop, checks the preceding output and runs the literal controls. Constituent commands executed separately and shell syntax checked. Inference costs unknown. Evidence manifest f4f2692c8918069202f87b4e43f2b3068904afa9c15eeaf121372387b8bde3ad.

Next seek an exact structural boundary with direct consequences for the solver. Does a canonical alignment of equal lines make a separate source-injectivity certificate unnecessary?
