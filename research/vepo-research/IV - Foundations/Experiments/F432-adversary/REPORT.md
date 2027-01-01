# Sharp price of a complete divergence report

Saved ed18fa0a1505264445eac3783d4698d18a47120b63fdae2e2b832645bc480744, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 19f4f2f5b4eb5f1c4786197d0fb5d16f2a1b89c2c3cfb13f48ae3208caca41c5. Keep consecutive site IDs, n a multiple of fixed d≥2 and unrestricted F425 partner-pool probes. With arbitrary feedback the minimum worst-case query budget for all masks is

    ((d−1)(d+2)/(2d)) n log2 log2 n + O_d(n).

This holds for exact protocols and for randomized constant worst-input success. In contrast an exact procedure takes Θ_d(n) expected probes on a uniform random partition. Fix the labeling before the adversary chooses the partition.

## Upper bound

Let b=ceil(log2 n). Query a site for partners whose highest differing bit belongs to any chosen subset of positions. Locate the first occupied position by binary search, checking the entire remaining suffix for any occupancy before each new search. At most 1+t(1+ceil(log2 b)) probes if t positions occur. Summing t within one group gives the external path length of its compressed binary trie. The maximum over d-leaf trees is D=(d−1)(d+2)/2 by the [maximum Sackin index](https://arxiv.org/pdf/1801.10418). Indeed the root adds d to the sum for its two children and the convex quadratic is maximized by the 1 and d−1 split. This proves the leading upper bound.

## Lower bound by permuting occurrences

Sol adversary432's doubled-cube argument already gives the order with an elementary matching count, related to [hypercube tilings](https://web.math.princeton.edu/~nalon/PDFS/hypcube11.pdf). To attain the coefficient let k=floor(log2(n)/(4(d−1))), L=k(d−1) and s=floor(log2(n)/2). Pack as many complete consecutive aligned blocks of 2^(L+s) sites as fit. Each has 2^L cells indexed by L-bit prefixes p and 2^s distinguishable suffix slots per cell. For large n divide the L positions into d−1 consecutive bands of k positions each, from high to low.

Choose one position j_i per band, and for every prefix p make one group in the cells

    p XOR 2^j_1, ..., p XOR 2^j_(d−1), p.

These cells are distinct. At the ith listed cell the occupied positions above the suffix are precisely j_1 through j_i, shifted by s, with the final cell using all d−1. There are no lower divergences within this group. Over all choices and prefixes each cell receives d k^(d−1) occurrences, equally many per role since flipping a bit is bijective. Repeat the entire collection as many times as fit in the suffix slots. Fill every remaining site arbitrarily in fixed d-sets across the universe. This is possible since the used count is a multiple of d. Fewer than 2^(L+s)+n d k^(d−1)/2^s sites are left over, hence o(n/log log n).

In each cell reserve disjoint suffix slots per role. For a role at depth t the M slots assigned to it have k^t equally frequent mask values. Permute these occurrences independently within every cell and role. Assigning an occurrence to a different slot cannot affect the masks on its partners since the prefix is fixed. The number of distinguishable assignments is M!/((M/k^t)!)^(k^t) ≥ (k^t/e)^M by elementary factorial bounds. Summing log counts over cells and roles gives at least (D/d)n log2 log2 n−O_d(n) bits, since the role depths sum to D. Take one input per distinct report. A q-probe decision tree succeeds on at most 2^q such inputs, and the same average bound holds when mixing trees. This proves the coefficient. The argument counts report diversity, without needing the queries to be local for the lower bound.

## Uniform control

Scan positions high to low at each site. Before testing a position, ask if any partner remains in its own current prefix interval apart from itself. Stop on no. After r positions the chance of continuing is ≤min(1,(d−1)2^(b−r)/(n−1)) by a union bound over partners. Summation gives O_d(1) expected probes per site. F431's entropy lower bound gives Ω(n) for exact binary decision trees. A random relabeling helps only if the requested masks may be redefined using that labeling.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Cube perfect matching counts 1,2,9,272 through dimension four. Seed 432 suffix assignments checked at (d,k)=(2,4),(3,3),(4,2). Binary searches checked for all subsets of sizes 1 through 4 at widths 4,8,12,16. Uniform pair scan at n=128 cost 79360 probes over 16256 site incidences. 500070 charged units including replay. Inference unknown. Next separate batch count from total cost for typical or relabeled transactions.
