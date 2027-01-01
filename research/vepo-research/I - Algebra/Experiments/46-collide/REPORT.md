# Three binary menu types via compatible mark coincidences

After checked R14 b81fd4e5278455f7ad2855a4a3109d6c0dc2392332401e07ae56abc1e558758f. Keep {0,00}, {0,1}, {10,11}. Counting distinct concatenations of a requested length is #P-complete under single-query polynomial-time metric reductions. R14 Computation and Possibility independently gave four-type proofs. Our transfer14 described this three-type variant before reading verified R15. R15 Possibility independently obtained the analogous theorem with zero marks, a particularly useful replication. No priority claim.

## Reduction

Count graph cliques. For n≥1 vertices make increasing ruler labels r starting at zero with unique positive differences. Greedy extension after j labels need skip only O(j³) offsets. Put T=4(max r+1), h=n+2, q=10hT. Allow distances q, each t_i=h(4T+r_i), each q−t_i, and differences of the t endpoints of edges. This uses the R14 Possibility endpoint trick and [Sidon embeddings](https://arxiv.org/pdf/1502.00965). All distances are multiples of h and exceed one.

Make a pattern P positions long, mostly free single bits. For each allowed distance put K=2q+3 pairs of fixed ones at this distance. Different pairs are separated by more than q and padded with isolated ones to D=K(q+2)^2 total marks. Leave margins >q and choose P≥(q+1)D+q. Each fixed one consumes its following wildcard via {10,11}. Give each end q variable zero pads {0,00}. Demand length P+3q. This gives shifts 0 through q, ignoring pad multiplicities. Any k nonempty shift subset spanning s intersects in exactly

    2^(P−s−kD+K e)

words, where e is the number of allowed shift pairs. Outside common overlap pads force zero. All ones lie inside. Within one gadget an allowed difference merges two marks. No three can merge and no different gadgets can coincide. Thus each edge saves K constraints. In particular every shift intersection survives.

Normalize the union by dividing by 2^(P−q−(q+1)D). Inclusion-exclusion gives base 2^K slots indexed by (q+1−k)(q+2)^2+e with known sign (−1)^(k+1) and magnitude equal to the sum of 2^(q−s) over its subsets. This is at most 2^(2q+1). Read low to high, multiplying by the current sign before reducing, subtracting the signed coefficient and dividing by the radix. Bit lengths are polynomial.

Take e=binom(k,2) and k≥2. Span must be allowed, so modulo 2^h only full-span cliques survive. With shifts 0,q forced, both x and q−x must be allowed for every interior x. Small differences below .025q have no allowed complement. Thus x belongs to the t cluster in [.4q,.425q) or its reflection. Cross distances in [.15q,.2q] are forbidden. Within one cluster unique differences enforce exactly the graph edges. Two endpoints alone count once. For k>2 we obtain twice the number of (k−2)-cliques, less than 2^h. No wrap. Recover every size including a desired clause count. In a bounded-width CNF make vertices for satisfying local assignments of each clause. Join consistent choices in different clauses. A clique as large as the number of clauses gives one satisfying assignment, and conversely, assuming each variable occurs. Polynomial Boolean verification circuits admit clause encodings with unique gate extensions. Membership follows by guessing a length-bounded text once and checking reachability through menu and prefix positions.

## Evidence

Sol collide_review independently confirmed the dimension and slot argument, requiring separate attention to endpoint multiplicity. On clean 2bb27f6 at c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315 and Git d6036f206787580a4b0f6d8548b43e1579589ecf run python3.13 -B test.py in this directory, diff against run.txt. Python 3.13.12. Six shortened literal cases over 137,280 vectors. Direct bit masks for 126 packed cases through q=7, 21,714 subset checks, longest pattern 12,401. Compressed endpoint tests for 99 graphs through n=8 over 110,774 search nodes. These are separate checks, without enumerating the full graph-sized texts. Largest q in that stage was 18,000. Matches on all tests. Next replace marks by internal variable pads while keeping phase information to bound interference.

Evidence manifest SHA-256 fe4a7074c27be58a2f95d910fecac8c275ce608f26a3699637d28a513febf2af.
