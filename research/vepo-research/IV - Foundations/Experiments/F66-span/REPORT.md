# Exact feedback cost of finding one witness

Consider a finite-dimensional rational space of possible measurements. An unknown linear functional gives the answers. Exact data already specify its restriction f to a subspace V. A finite dictionary D spans the space. Find an element of D whose answer is provably nonzero, assuming f is nonzero. For x write ℓ(x) for the least number of dictionary vectors whose span contains x. Define

    t = min {ℓ(x) : x in V and f(x)≠0}.

With arbitrary linear probes, unlimited local computation, r waves and deterministic worst-case budget b=ar+v, 0≤v<r, one can succeed **iff**

    (a+1)^(r−v) (a+2)^v ≥ t.

This is an integer form of the affine single element recovery bound. In dictionary coordinates the unknown is the vector of answers on D, constrained to an affine space by the initial observations and dictionary dependencies. Hence the underlying reduction is directly related to [Rossman, Round-query tradeoff for Single Element Recovery on affine sets](https://users.cs.duke.edu/~br148/single-element-recovery.pdf). The application below identifies the relevant dictionary for arbitrary team defects and gives matching schedules with much more restrictive queries. No claim of priority for the general affine principle.

## A lower bound that survives arbitrary regrouping

In each wave let W include V and the new probes, with dim(W/V)≤q. Let k=floor((t−1)/(q+1)). Extend f to W to vanish on all x∈W of length ≤k. For consistency, take a basis of the images of such short vectors in W/V using at most q short representatives. Subtract from any short vector a combination of these representatives to land in V. The difference has length ≤(q+1)k<t by subadditivity, so f already vanishes there. Setting all representatives to zero is consistent. Complete the extension arbitrarily. The new t is at least ceil(t/(q+1)).

If t>1 no dictionary witness is forced. Measured dictionary vectors have value zero and any unmeasured independent one can be assigned zero in some completion. Iteration gives a necessary product of (q_i+1) at least t on the adversarial transcript. This product is maximized at equal sizes up to one under the total budget. For sufficiency take a known nonzero combination of t dictionary vectors and split into q+1 nearly equal groups. Evaluate the partial sum in q groups, infer the last, and retain one with nonzero answer. Repeated ceiling division attains the product law. This is identification with logical inference allowed, without a separate measured-receipt condition.

## Arbitrary teams, measured receipts

Use m≥2 positions and a positive rational u on subsets, normalized to one on the empty set and all singletons. The supplied grand total differs from one. Require three observed values u(P),u(Q),u(P∪Q) for disjoint teams with u(P∪Q)≠u(P)u(Q). Preexisting values count as observed. The same exact budget law holds with t=m−1, whether the teams must be ordered or may be assigned freely. It holds for the class of all such u and already on pair interactions alone.

For the lower bound restrict u(S)=2^(D F(K_S)), with K_S the incidence vector of the edges of the clique on S and F an unknown rational linear functional on edge space, initially F(K_all)=1. The dictionary is all nonempty complete bipartite edge sets with disjoint sides. A violation means a nonzero answer on that biclique because K_(P∪Q)−K_P−K_Q is its incidence vector. Thus even free inference and any subset probes face the preceding lower bound.

Exactly m−1 bicliques are necessary to span K_all over the rationals. Stars to later vertices suffice. If fewer sufficed, pick a nonzero real vector with coordinate sum zero and with sum zero on the first side of every biclique in the linear combination. There are fewer than m constraints. Evaluating edges ij against x_i x_j gives zero on each biclique but −Σ x_i²/2 on K_all. This is the signed form of the [Graham–Pollak argument of Tverberg](https://onlinelibrary.wiley.com/doi/10.1002/jgt.3190060414).

To make the powers rational without changing adaptive choices, fix the extension rule for every possible bounded sequence of subset batches before the first reply. Each sequence gives rational answers and admits a rational completion. Include completions setting individual unforced dictionary entries to zero if needed. The set of all such sequences and entries is finite, independent of the numerical replies that a given algorithm will use. Choose D once clearing all denominators in all those completions. All factors 2^(D F(edge)) are positive rationals, including on the actual adaptive path. The bound does not restrict their bit lengths.

For the upper bound use nested prefix values at sizes one through m. Endpoints differ. Query boundary prefixes of q+1 nearly equal groups of the remaining gaps and retain a group with unequal endpoint values. On reaching one gap the two observed prefix values and the added singleton give the three required receipts. This also works outside the pair model. F65's randomized one-wave advantage for free assignment and bounded interaction order therefore depends essentially on allowing a probability of returning no witness.

## Evidence

Sol free_cuts independently obtained a quotient circuit argument on vertex support with a weaker threshold and identified the need to scale before adaptive queries. Using edge space instead makes the dictionary length exactly m−1.

Deterministic Python 3.13.12, python3.13 -B verify.py. For m=3,4,5 checked 1,11,326 static query sets through m−3 additional calls. Exact elimination confirmed that all bicliques within each observed span could simultaneously be made zero with grand clique value one. For m=6, after each first-query size 2 through 5, a common first answer works for all 56 choices of the second size-and-location set. Those first answers were 0,0,1,1 on the additive scale. Enumeration uses symmetry of the first query, then all proper nonsingleton subsets for the second. 97045 biclique checks under 120000 reservation with unused 50000 retry. Manifest 3f227b5aacb96c09e8fe9252e5a32694f95e99d1a941d45a9da69edf354ffd4c. No saved source change, timing or inference cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next ask whether several independent discrepancies can share probes when a single linear evaluation can mix tasks.
