# A local sampler for safe setup groups

Keep F102's uniform half-panel, revealed anchor, and setup charged per touched triple of nonanchor names. Allow n≥10 even. Preassign disjoint cells of H=3h names, h≥2, leaving any extras untouched. Publish one partition into triples in each cell. Impose the following local interface. For every r local hits, the menu distribution must be the same, and after observing the partition every single-name and pair probability conditional on r must be as under the uniform r-subset. The actual r stays private. Use independent internal draws given the local totals. This restriction trades off global optimality against working on small cells.

**Theorem.** For every local total r the minimum expected number of touched triples is r−q+L(q), q=r(r−1)/(H−1). The function L is a lower convex hull computable using O(h) points. A single family of samplers attains all these minima and the joint disclosure is safe on every input fault set. In the successive limits n→∞ then H→∞, the expected cost per cell under a uniform opening is

    3h/4 + √H/(6√(2π)) + o(√H).

Two triples per cell yield no gain. Three already reduce cost from .875 to .8408203125 per triple in the first limit. This charges setup only on the first call, with no claim about total execution time.

## Hull

Let k count full triples and j count within-triple pairs of hits. The occupancy counts in order from zero to three are

    (h−r+j−k, r−2j+3k, j−3k, k).

Keep integer k between max(0,r−2h) and floor(r/3). For each k, retain both endpoints of the nonempty integer interval

    max(3k,r−h+k) ≤ j ≤ floor((r+3k)/2).

Form the lower convex hull of these (j,k) points. Endpoint reduction is exact because intermediate points on the same horizontal segment add no constraint. Each posterior must have E j=q by summing over the H within-group pairs. Minimizing E k gives the lower boundary L(q). Thus the formula follows by counting nonempty triples.

Select a uniform partition for each cell. Conditional on r, interpolate between the two bracketing points, possibly just one, permute the occupancy counts uniformly across triples, and choose the named hits uniformly within each. Conditional singles and within-triple pair probabilities are correct by symmetry and the hull constraint. Cross-triple pairs then have the required probability by subtracting from C(r,2). Unconditionally given r the names are uniform by permutation symmetry. This can generate an opening from scratch. Draw the anchor state and totals from their usual hypergeometric law, keeping totals secret. Equivalently, given an existing opening, choose the same histogram and assign the r hit and H−r other names uniformly into its slots, forgetting all grouping order. The latter route must not expose how the groups were formed. Sol local_cells independently derived the endpoint reduction. Compare [Prékopa, Subasi and Subasi](https://www.ejpam.com/index.php/ejpam/article/download/87/14) on binomial moment optimization. The discrete feasibility set here describes an entire partition at a fixed total.

## Why the disclosure is safe

Let N=n−1, b the anchor inclusion, m=n/2, R=m−b. Cell totals conditional on the published partitions and b have their unmodified joint law. The local interface therefore preserves the global single and pair probabilities, and all triple inclusion probabilities spanning cells (with leftover names ordinary uniform conditional draws). For three names in one cell let u,v,w be the all-hit probabilities on one, two and three groups respectively, after averaging over totals. Let u₀=C(R,3)/C(N,3) be the unmodified value. The uniform conditional local sample was feasible, so u≤u₀ by optimality. At a given total, counting the extensions of a fixed pair within a group, or across groups, as in F102, then averaging, gives

    v = u₀+(u₀−u)/(H−3),    w = u₀−4(v−u₀)/(H−6).

For h=2 every histogram at fixed total has its expected full count forced by the within-pair expectation. Directly, r≤2 gives none, r=3 mixes (3,0) and (2,1) with fixed probabilities, r=4 mixes (3,1) and (2,2), and r≥5 forces the counts. No three-group equation is needed then. For h≥3 all three probabilities are at most 7u₀/6. Thus the single-hit risk on any nonanchor triple is at most 3b/N+7u₀/2≤m/N for m≥5 by substitution. F102's empty-pair and anchor arguments cover every other size. Releasing r or the histogram could invalidate this.

## Cost of locality

At a feasible integer j the least k is max(0,ceil((2j−r)/3)), since every other constraint is an upper bound on k at fixed j, apart from nonnegativity. Consecutive feasible j values differ by at most two. The graph of r-subsets linked by replacing one name is connected, and such a replacement changes j by at most two. Interpolating around q and using convexity gives

    L(q) = max(0,(2q−r)/3)+O(1)

uniformly. As n grows first, r tends to Bin(H,1/2). Then E(r−q)=H/4 and 2q−r=r(2r−H−1)/(H−1) differs from r−H/2 by a term of bounded expected absolute value. The positive-part expectation of r−H/2 is asymptotic to √H/(2√(2π)) by the normal limit and bounded second moment after scaling. This proves the cost expansion. The public partition can be large in bits even though the sampler is small.

## Checks

Python 3.13.12, python3.13 -B verify.py. Exact comparison to all feasible histogram pairs at h=2 through 8. Hull checks through h=128, mixed-risk bound through n=608. Scaled excess .0671253 at h=128 versus limit .0664904. Charged 60922 under 180000. Manifest 8248cd5d3286709ba2ded3939ddaf645a3bc301ce0498e47ae821644fc04d52f. No inference counts or timing. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 67e1ed143863523e7f50a711648ba4cec0343f3015b60478de19343a8c35072f, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next implement the local sampler with a strict boundary between a public partition and a private draw on the pinned proposal.
