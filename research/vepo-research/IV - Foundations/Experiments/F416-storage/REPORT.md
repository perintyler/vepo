# A near-minimal index must share between triples of branches

Saved 0000cc309fc0b4066a59bdc600cb4dbef0c5507a765eb16ff2ee6dee57d84bae, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence a9deddd68b561a38f2312254d5c1c6f81c380d725e6284b21ae31f912a52c273. F415 model. To identify at most two edits among N∼q²/2 sites by two successive batches of q reads, with each site in at most two persistent OR summaries, the least possible leading storage is q²/6 records. At this leading minimum almost all records outside the first batch meet exactly three first branches. Almost every pair of first branches shares exactly one outside record. These are record counts, ignoring the cost of listing their contents.

## Lower bound and stability

By F415, sites with zero or two first memberships total O(q^(3/2)). At most q further sites have just a single first membership and no other record. Thus E∼q²/2 sites join a first record to an outside record. Let d_v count such neighbors at each of m outside records. No pair of first records can share two neighbors, since that would form a four-cycle. Hence

    E²/m ≤ Σ d_v² ≤ q(q−1)+E.

It follows that m≥(1/6−o(1))q². If m∼q²/6 both inequalities are tight to leading order. In particular Σ(d_v−3)²=o(q²) and only o(q²) pairs are missing. Exceptional vertices cover o(q²) pairs by the same square bound. Sol storage416 used a weaker all-zero path cover permitting sequential feedback in the last batch. Restriction to the actual first-batch records is justified by the simultaneous all-negative branch bound from F415, giving the sharper constant here.

## Construction

For q'=3m'≤q maximal with m' odd, use the [Bose construction for Steiner triple systems](https://www.eecs.uottawa.ca/~lucia/courses/7160-17/slides/04SteinerTripleSystems.pdf). Take the q' points (x,i) in cyclic groups of sizes m' and three. Use each vertical triple of fixed x. For every unordered distinct pair x,y and every i, add ((x,i),(y,i),((x+y)/2,i+1)), with division by two in the odd group. Each same-level pair determines its third vertex. A pair across successive levels either lies in its unique vertical or determines the other first-level point uniquely by solving the average equation.

The first records are points, the other records triples, and sites their incidence edges. There are q'(q'−1)/6 triple records and q'(q'−1)/2 sites. Query the points. At most two positives occur. Inspect the union of incident triples, at most q'−2 reads for two distinct points. This gives the entire nonzero support since every changed incidence touches one of those points. The bipartite graph has no four-cycle so F415 decodes it uniquely. This saves a factor three in leading storage over private leaves with the same two invalidations per site. No claim of retaining the positive second-order term from F415.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Exact pair-coverage checks and exhaustive change sets through q=27, including all 61777 cases on 351 sites with 117 triple records. A duplicated pair across two triples fails decoding. 761304 units with replay. Inference unknown. Next ask why a third changed site can prevent this reuse entirely.
