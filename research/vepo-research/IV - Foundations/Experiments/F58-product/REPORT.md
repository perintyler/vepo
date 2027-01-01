# The cost of a single shared choice across many fields

Take d separately length-constrained fields. Field i has n {a,aa} sites on each side of a b marker and exactly n long sites, giving a coordinate j_i in [0,n]. Assume a fixed binary tree of unary byte predicates. Each wave probes once inside each exposed unresolved prefix. Each probe reveals its whole path and all reachable siblings, requiring one call per reachable leaf overall. Draw independently from a fixed positive law conditioned on each prefix.

Suppose the law is a mixture of r products across fields. In each product each field uses arbitrary independent positive site odds conditioned on that field's length. With **absolute constants for all d,n,r≥1**, the minimum over such laws of worst expected completion is

    Θ(d log(n+1) + dn r^(−2/d)).

The same lower bound works for any mixture of products whose field marginals have successive log ratios decreasing by ≥1/n. This holds here by Newton's inequalities on the two elementary symmetric coefficients in each field, as in F56. This setting differs from F57's one shared length.

In bits b=log₂ r, the penalty per field falls as 2^(−2b/d). Thus to reach O(d log(n+1)) waves as n grows one needs b≥(d/2)log₂(n/log(n+1))−O(d), sufficient up to O(d). This counts support of a global latent choice. It implies neither a runtime lower bound nor an entropy lower bound. Independent local mixtures can be represented by d small lists without writing the exponentially many global combinations. A direct uniform draw per surviving coordinate is even simpler here.

## Upper and harmonic lower

Set g=min(n,floor(r^(1/d))). Use independent local mixtures of g equal components. In each, at a midpoint v of the g equal intervals in [0,π/2], use left odds tan⁴ v and right odds 1. With p=sin² v the law is proportional to squared Binomial(n,p) probabilities. The nearest angle to arcsin √(j/n) has Bernoulli divergence D(j/n||p)≤C/g² by the F56 derivative bound, including endpoints. The mass at count j is therefore at least exp(−2Cn/g²)/(g(n+1)²), using the binomial mode at parameter j/n and bounding the sum of squares by one.

Globally there are g^d≤r components. Log inverse minimum probability is O(d log(n+1)+dn r^(−2/d)). On any target path the wave of the terminal probe is one plus independent Bernoulli delays with means equal to the conditional probabilities of leaving the path at each split. Indeed after following the path an inherited sample has the same conditional law as a fresh one. Their means sum to at most log inverse leaf probability by telescoping −log(1−p). Exponential moments at one and a sum over at most (n+1)^d leaves give the stated upper bound. For the logarithmic lower bound peel the values of each coordinate in descending conditional probability, continuing to the next coordinate only at the last value. The largest remaining mass is at least average. This gives expected delays ≥d(H_(n+1)−1) using the harmonic number.

## Lower bound by random coordinate deletions

Put q=n r^(−1/d), L=floor(q/128). Assume L≥10 ln(n+1), otherwise q²/n=O(log(n+1)) and the harmonic bound suffices. Take one mode vector per product. There exists z in [L,n−L]^d at L1 distance ≥4dL from every such vector. A lattice ball contains at most 2^d binom(4dL+d,d)≤[2e(4L+1)]^d<(q/2)^d points by counting unsigned compositions then signs. Even r such balls miss some interior target. This is an elementary volume argument related to lattice covering, e.g. [Lee spheres](https://arxiv.org/pdf/2610.34805). No perfect covering property is needed.

Restrict to the box of half-width L around z by individual coordinate equalities whose positive answers terminate. Consider any later box formed by shaving individual faces while retaining z. For one component let a_i be the absolute distance from its marginal mode to z_i. If a_i>L, the endpoint toward that mode has conditional probability at least 1−exp(−(a_i−L)/n)≥(a_i−L)/(2n). Indeed probabilities fall geometrically inside the interval by the log ratio assumption. The component remains a product under these restrictions. Sum over the 2d oriented faces, temporarily counting both endpoints even for a singleton interval. The result is at least 3dL/(2n). Averaging with the posterior preserves this inequality.

For T=floor(dL/2) attempts pick a uniformly random oriented face with replacement. Delete that endpoint by one equality unless it has reached the target. A skipped attempt contributes zero. This randomization chooses an observer before seeing probes. Each end is exhausted after L selections. At every attempt the probability that the selected end is exhausted is bounded by the upper tail at L of Binomial(T,1/(2d)), at most (e/4)^L≤L/(4n) by a union bound on L draws. Given the box, average delay before skips is ≥3L/(4n). Each exhausted face loses at most one on selection, so the unconditional mean delay per attempt is ≥L/(2n). Linearity gives Ω(dL²/n), and at least one fixed observer achieves this expectation over probes. The advantage of randomizing face choices in the proof is to preserve coordinates that account for a large fraction of the distance even when few in number.

## Evidence and scope

Sol many_fields independently obtained an absolute Ω(d+dn r^(−4/d)) by keeping half the coordinates far and greedily trimming a high-probability face. This confirms order dn under exp(O(d)) components. The volume and random deletion argument closes the exponent gap.

Exact rational enumeration of random attempts on eight jobs n=24,d=2…5. The adversarial mixtures used three tilted corner laws and controls equal odds. Their normalizers agree by reflection. For d=4,L=3, six attempts added mean 2.935643 delays against .489314 at a central control. Every state checked the summed endpoint inequality and the exact binomial exhaustion probability. Only the delays after restricting the box were measured. A finite check cannot certify the asymptotic regime.

Python 3.13.12, deterministic python3.13 -B verify.py. Reserved 114450 units including margin under 175000. Manifest 9513d8051b6479fc3341fbe2479e436ed64cbeceddf094ea7a147fcc08681885. No timing or model cost estimate. No source change. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 37f2a34cb6413b75a35116cfd085634ff2a8e87b272d5bf9d427bd247926665f, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next design a general local alternative for variable-length menus, where boundaries can be ambiguous and independent field sampling may fail.
