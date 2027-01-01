# Exact price of doing all inspections at once

Saved 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c9cd0616d50a7c6db381520fe3d93825965c4eba51fb5587297bb50764191622. Compare F350's minimax risk comparison and the [decision-tree viewpoint](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v12i1r3). Known workload laws may have arbitrary correlations. Compare the optimal fixed omission against the optimal adaptive tree both inspecting n−1 distinct bits. Threshold above r successes, using duality to take 0≤r≤(n−1)/2.

For r=0 the costs coincide. Otherwise the supremum of the fixed penalty is 1−1/ν where

* r=1 gives ν=2;
* r=2 gives ν=n/2 at even n and at n=5, ν=13/4 at n=7, ν=floor(n/2) at odd n≥9;
* r≥3 gives ν=n/r.

Thus an additional required success can greatly increase the worst benefit of coordination even while the inspection budget is unchanged.

## Fractional matching

Fix an adaptive tree. For each rank-r input it resolves, take its active set. For each rank-(r+1) input it resolves take its inactive set. Exactly these edges of a hypergraph require consideration. A fixed omission strategy with index distribution q increases loss on each such row by one minus the edge's q mass. Other rows cannot suffer a positive increment. By F350 the worst gap equals the largest uniform conversion penalty across target trees. For a fixed tree the maximum guaranteed edge mass is the reciprocal of its fractional matching number. Indeed a distribution with minimum mass t scales to a fractional cover of total 1/t and conversely. The dual linear program packs nonnegative edge weights subject to each vertex carrying at most one. Thus ν is the maximum such matching number over trees. Empty cases have no positive penalty. Every edge has size at least r, bounding ν by n/r.

The r=1 case follows from the root-neighbor mixture in F350. At r=2 the lower edges form a tree. For even n a path has a perfect matching. For odd n=2s+1, a smaller color class of the tree covers the lower edges with at most s vertices. If upper-complement edges have total packing mass t they each meet a size-s extension of the cover in at least s−3 vertices since they omit only three. Total mass ≤s+(4−s)t. At s≥4 the path lower bound s is therefore exact. At n=7 we also have total mass ≤7/2−t by counting incidences. Combining gives 13/4. At five use the general bound 5/2.

Scan in order to the first success then leave the following check unobserved, filling other probes. If success never arrives leave the last check unobserved. Every consecutive active pair is resolved. At seven use path pair weights (3,1,2,2,1,3)/4 and weight 1/4 on the complement of active triple 246 in one-based notation. Sol seven351 observed the scan resolves this triple too. At five use weights 1/2 on pairs 12,23,13 and one on 45, taking 13 as complement of active triple 245. The same scan works. The packings saturate all capacities.

For r≥3 take each cyclic interval of r active indices with weight 1/r. Probe index zero. If absent the active interval lies on the remaining linear path. If present, all remaining active indices form a consecutive segment of length r−1 in the concatenation of the r−1 positions before zero and the r−1 after. In either case scan that list to the first success and leave the following position unobserved. Fill other slots. This always leaves an active bit on those rows, since the segment length is at least two. Complete the rule arbitrarily on inconsistent prefixes. Each vertex belongs to r intervals, so the bound is tight.

Python3.13 -B offline.py reproduces first.txt. Exact witness workloads through width 34 checked by direct omission and comparison with every fixed index. The closed form argument handles all widths. First pass 145988 units with one replay reserved. Inference unknown. Next seek the penalty at more than one round for three-success gates.
