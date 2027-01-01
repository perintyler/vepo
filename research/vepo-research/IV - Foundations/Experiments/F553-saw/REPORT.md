# A piecewise linear price for independent release chains

Saved 70378de89d70d267a8677b21f20114e53df920a2ed4c8eaa97b4283b6ac1ff5a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e48ee76c534519f4647ffdd4a50e152895bcb056b2f3f59dc4952f6a8f57f1cd.

F552 with arbitrary positive lengths L_h and common page capacity b. Minimize deterministic worst reads under two committed waves, storing each raw bit exactly once. Permit partially filled pages. For x=L_h/b=3k+z with k a nonnegative integer and 0≤z<3, put

    f(x)=4k+min(2z,z+1).

The optimum is ceil(∑f(L_h/b)). Thus independent chains can share some fractional costs. Three chains of five at capacity three cost eight instead of nine when the storage budget is unconstrained.

## Lower bound with fractional deficiencies

Use the three demands, private and central classification and [topological Hall](https://arxiv.org/pdf/2511.04863) argument of F552. Put e=max(0,z−1). Choose three demands if the private count is at most b(2k+1+e), two side demands otherwise. For the three-demand construction join the base complex with k copy factors per side and another k central copy factors per side. For the two-demand version use 2k per side. In both cases at most 2k representatives can be lost on choosing the indicated reply.

On any family of page colors, let w be this chain's unread bit count in units of b. When the base is contractible the condition is automatic. Otherwise both sides occur. In the three-demand version without central sites, w≤2k+1+e and 2k factors are available. With exactly one central side w≤3k+z≤3k+1+e and 3k factors are available. In the two-demand version the total remaining count is at most twice the length minus the private count. Hence w≤6k+2z−(2k+1+e)≤4k+1+e, with 4k factors. Thus every nonempty chain contributes connectivity in the F552 counting convention of at least w−e.

For P pages and U unused raw slots, add floor(U/b+∑e) universal discrete factors. Integer rounding is valid because the page family size and sum of the available join counts are integers. The Hall proof now forces at least P−floor(U/b+∑e)−∑2k = ceil(∑f) pages.

## Upper by pooling first reads

For each chain buy a high A suffix of length X and low B prefix of length Y. The middle length C=L−X−Y is nonnegative. With both marks stop, with a high mark inspect all remaining B, with a low mark inspect all remaining A. With no marks check the middle on both sides. The private unqueried A and B ends have lengths Y and X.

If z≤1 take X=Y=kb. Move zb bits on each middle side to a common pool for unconditional acquisition, ignoring those extra observations in branch choice. Remaining groups each have k whole pages. The two waves use at most 4k dedicated pages plus 2zb pooled bits.

If z>1 write z=j+α with j=1 or 2 and 0≤α<1. Take X=(k+α)b, Y=(k+1)b. Put the αb fractional first bits in the common pool. Each middle side occupies k+j−1 whole pages. The private ends each take at most k+1 pages if stored separately. The first wave uses 2k+1 dedicated pages plus the pooled bits. The second uses at most 2k+j pages. This totals f. Pack the common pool once across chains and buy it in wave one. Storage slack can remain on conditional pages.

## Check

Python3.13.12 -B offline.py reproduces first.txt. 608520 units inclusive. All status counts and induced types for lengths 1 through 15 at capacities 1 through 4, all pairs of extreme marks for the corresponding constructions. The first-pool cost is charged in bits before global rounding. Sol recovered simultaneous minimum storage for one chain and ruled out six initial reads for a compact three-chain length-five example. Inference unknown. Next determine whether the minimum storage of ten pages for that instance forces a higher read cost.
