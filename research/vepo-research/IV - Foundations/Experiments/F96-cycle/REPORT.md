# Local mask visibility and simultaneous missed diagnoses

Use the conditionally independent F95 policies with exact single-hit stopping and completion otherwise. k sites, fixed public seed, local draws hidden except along incoming edges in a directed graph. Each site may choose one of two double faults A,B sharing a name after seeing the incoming openings. Let p=n/(2(n−1)). The amplification of simultaneous failure over p^k equals

    W(G)/2^k,

where W is the maximum number of successful assignments of symbols in {0,1,*}. Each vertex must guess its own binary symbol using incoming symbols. Stars always succeed. This restriction to two choices is important.

## Reduction

For a local opening record which doubles are split. The types only A, only B, both have probabilities p/2 each by the common-name calculation in F95. The fourth type precludes simultaneous failure. Label the three live types 0,1,* respectively. Conditional on the public seed all draws are independent. Residual details in the openings cannot improve the maximum. Pre-sample a full opening for each possible type at each site from its conditional law. For any fixed such table all input rules become deterministic local guesses, and averaging cannot beat the maximum. The converse uses only the types. Thus every winning assignment has weight (p/2)^k. This reduces an audit question to a variant of ordinary guessing games, as studied without these stars by [Gadouleau and Riis](https://arxiv.org/pdf/1010.2619).

For each active (nonstar) set S let N(S) be the best ordinary binary count on the induced graph. If everyone knew the active set, the exact count would be U=Σ_S N(S). Local visibility gives W≤U. On a DAG W=2^k, one solution per S by topological evaluation. On a directed cycle W=2^k+1 by the same argument on proper subsets and copying the predecessor when present. On a complete bidirected graph W=(3^k+1)/2, since parity on active vertices gives 2^(|S|−1) solutions for nonempty S and any one bit is fixed by the others. Counts multiply on disconnected components.

## A five-site obstruction

For a bidirected path the active runs are independent with outside symbols fixed at stars. Each run of length r has at most 2^floor(r/2) solutions because its even positions determine all others. Pairing adjacent sites attains this for the ordinary game. Thus the generating function for U on paths is A/(1−xA)=(1+x)/(1−x−3x²) where A=(1+x)/(1−2x²) sums single runs including length zero.

Sol erasure_game independently identified conflicting requirements on the two length-four runs of a five-path. In fact the local solution counts for two length-2r runs shifted by one site sum to at most 3·2^(r−1) for r≥2. Number the union 1 through 2r+1, with everything else inactive. Project both solution sets onto the r even positions. Each projection is injective. In their intersection the interior r−1 odd positions are the same functions of the even bits in both runs. Conversely those interior bits determine every even bit, since position 2 can use the boundary star in the right-shifted run, position 2r can use the boundary star in the left run, and the remaining even positions see the same neighbors. Hence intersection size ≤2^(r−1).

For r=2 this costs at least two assignments. Exactly 57 of the oracle's 59 are attainable on five sites. Give priority to partner edges (1,2),(3,4),... and copy the other neighbor if the partner is missing or inactive, defaulting to zero. In a run with at least two sites this leaves one free bit per mutually copying pair. Such pairs are intact designated edges and isolated two-site runs. Thus the count only loses a factor two on even runs of length ≥4 starting at an even index. This proves attainment at five, and equality to U through four.

## Exponential loss relative to full knowledge

Partition a long path into disjoint seven-site windows and a remainder. Within a window group the two active patterns 0111100 and 0011110, where 1 means active. They cut off interaction with the exterior. With equal oracle weights four, the grouped local contribution is at most six instead of eight. Group independently across windows. Consequently W/U is bounded by the expectation of (3/4)^J under the distribution of supports proportional to their oracle counts, with J the number of grouped windows.

Given all exterior activity, the two patterns have probability at least 8/(128·16). Indeed the oracle exponent is maximum matching size, and adding seven consecutive sites can add at most four edges to a matching, counting the two boundary edges. Both patterns add exactly two. Successively conditioning on the other windows gives

    W/U ≤ (1−1/1024)^floor(k/7).

In particular, aggregate risk predictions that optimize each active support independently can be exponentially loose even when visibility is a path. The priority construction still gives at least 5^floor(k/2)2^(k mod 2) by ignoring cross-pair edges if desired.

## Evidence

Python 3.13.12. Replay python3.13 -B direct.py for priority counts and oracle values through nine. path.py initially had a transposed transfer, retained as failure. corrected.py enumerated nondominated prefix matrices through five then stopped at its planned guard entering six, and is not the replay. Matrix entry T[b][a] counts successful prefixes with last symbol a given next b. Each new neighbor column independently assigns each a to an output bit and admits stars regardless. Entrywise domination and independent relabeling of the two boundary bits preserve the optimum. Exact counts through five were 2,5,11,26,57. Direct lower counts at six through nine were 135,296,701,1537. Charged 1103+94696+30545=126344 under 180000. Manifest 6bca1bfa42fe611137b5b390dffc3de2feb025d90b47431485b2cb73b137114f. No timing or inference estimates. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 4f65fc42da56f52d057c12b96bdc0e4122d29f4585b4cd6cc451685af65f02de, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next, prevent or price cycles before any checks are disclosed.
