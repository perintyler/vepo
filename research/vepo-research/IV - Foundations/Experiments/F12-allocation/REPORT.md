# The value of a second verification round

**Two waves retain at least 5/7 of the number of proposals diagnosable sequentially with the same number of tests. The constant is sharp.** With unequal values even two waves can lose an unbounded factor. With matroid legality the sequential benchmark admits a polynomial planner and a greedy pre-generation recruitment guarantee. The analogous exchange law fails for simultaneous tests.

These claims concern exact worst-case diagnosis with zero or one defective proposal. A legal probe reports one bit, whether it contains that proposal. Admissible sets are hereditary. The aim is to select proposals whose entire fault status can be recovered. No obligation to merge them together. Arbitrary logical dependencies, unavailability during probing, interactions, repeated costs, elapsed time and native parse labeling have different models. In particular the Director's shared-object result shows why failure attribution cannot be assumed.

## Reduction to disjoint blocks

Follow the all-clean branch of a b-slot sequential plan. Let B_i contain proposals first tested at slot i. They partition the selected set, since an untested singleton aliases clean. Each is legal and has size at most 2^(b−i), since a first positive there leaves only b−i bits. Conversely test these blocks in order, using remaining bits to name the first positive's member by subset probes. Sorting by decreasing size preserves the bounds. Therefore for a given witness the worst legality allows all subsets of each block and nothing else. Every sequence of such block sizes is realized by this construction.

Consider q slots followed by r=b−q slots. On the all-clean branch put s early and t late tests in a particular block. It can contribute exactly up to

    (2^s−1) 2^r + 2^t−1

members, capped by its size. Each nonzero early word names a group that can use all r late slots. A still untested member needs a distinct nonzero word in that block's t late slots on the all-clean continuation. Assigning words achieves both limits simultaneously. The same argument adds the corresponding terms over any number of waves, multiplying each nonzero-word count by two to the number of later slots. A positive word pins a legal block, freeing the entire suffix. For two waves allocation.py maximizes over q and uses a dynamic program on both budgets, taking the highest weights up to each block's capacity. This is optimal given only this witness and heredity. It can leave value on the table when cross-block probes are legal.

## Proof of 5/7

Pad the sorted block sizes with zeros to length b. Budgets b≤2 are immediate. Choose the largest j≤b such that the largest size is at most 2C, C=2^(b−j). Then j≥2. If j=b, the first b−1 tests cover blocks of size at most two and one final test handles either a positive pair or the last singleton.

Otherwise divide sizes by C, put ε=1/C≤1/2, and write the normalized sizes as a_i. The largest is 1+x with 0<x≤1. Put A=sum of the first j, z=a_{j+1}≤1/2, t=sum thereafter ≤1/2−ε and N=A+z+t. Sorting and the geometric tail also give t≤z+1/4. We compare three schedules.

1. Width j−1 first covers the first j−1 blocks. On all-clean use the second wave for block j, whose size is at most 1≤2−ε. This retains A. Assume A<5N/7, or we are done. Equivalently A<2.5(z+t). Only the largest can exceed 1. Otherwise j≥3 and A>2+z≥2.5(z+t).
2. Width j first covers up to 1 per block in the first j, with room for z≤1−ε on the all-clean suffix. Loss is t+x.
3. Width j+1 puts two probes in the largest block, allowing 1.5 there, and one in each block 2 through j, allowing 1/2 each. The all-clean suffix gets up to 1/2−ε from z. If x≥1/2 the total is at least 1.5+2z−ε≥2.5(z+t)>5N/7. Otherwise put L=sum of the positive excesses over 1/2 in blocks 2 through j. Loss is at most t+L+ε.

If L>0, then N≥1.5+x+L+z+t. Set m=min(z,x,L+ε). The best loss is at most t+m. Now 2N−7t−7m≥3−m−5t−2ε≥0. If L=0 and z<1/2 there is no rounding loss, since sizes are multiples of ε. We have A+z≥1+2z≥2.5(z+1/4)≥2.5t. If L=0 and z=1/2 then A+z≥2≥2.5t+3.5ε. Both give the required fraction.

**Sharpness.** For b≥3 take C=2^(b−2) and sizes (1.5C,C,C/2,C/4,…,1), totaling 3.5C−1, with probes restricted to one block. Sequential testing covers everything. Two waves can take 2.5C by testing the largest then encoding the second. For the upper bound note that splitting d final slots across two or more blocks gives at most 2^(d−1) new members by convexity of 2^t−1.

* At q=1, the first group has at most 1.5C. A split suffix adds at most C, and a single-block suffix can reach at most the sum of the two largest blocks overall.
* At q=2, two initial probes in one group give at most 1.5C, then at most C. A split first wave gives at most 2C. To exceed 1.5C both largest groups must be touched, and at most C/2 remains in any group when both are filled up to C. More explicitly, a single-block suffix either serves a third group of size ≤C/2 or leaves the total within the two largest. A split suffix adds at most C/2.
* At q=3, first allocation 3, 2+1 or 1+1+1 gives respectively at most 1.5C, 2C or 1.5C. The suffix adds at most C/2.
* At q≥4, one group getting at least q−1 early tests gives total early coverage at most 1.5C+2^(b−q). Otherwise sum of 2^s−1 over groups is at most q(2^(q−2)−1)/(q−2)≤2^(q−1), using increasing cost per slot. Thus early coverage is at most 2C. The suffix adds at most C/4.

The resulting fraction tends to 5/7. The proof permits an empty final wave.

## Unequal values

Let loss factor be sequential optimum divided by the optimum using at most k waves of chosen widths on the same b slots. For arbitrary nonnegative weights with positive optimum, its worst case over hereditary families is

    Θ(b)                         for k=1
    Θ(max(1, log(b)/(k−1)))      for 2≤k≤b.

A single wave can name any one sequential block. For a matching example take the first floor(b/2) blocks of sizes 2^(b−i), unit total value each spread uniformly, probes inside one block. A block with fewer than b/4 probes can cover at most a 2^(−b/4) fraction. At most four others exist. Even equal values have linear one-wave loss under a uniform matroid of rank R=2^floor(b/2) with ample proposals. Sequential testing covers at least floor(b/2)R. Fewer than b/16 ones occur in at most O(R) different words, by summing binomial coefficients with weights (1/15)^j and bounding by 15^(b/16)(16/15)^b. Heavier words consume at least b/16 of only bR available incidences.

For the k-wave upper bound group sequential indices as singleton 1 and the left or right halves of [2^j,2^(j+1)−1] for j≥1, clipping at b. One choice of sides retained consistently has at least half the value. At each retained half, cumulative widths including index 1 are at most 2^j. Thus each block fits the suffix following its grouped wave. Keep the k−1 heaviest groups in their original order, leaving unused slots for final decoding. There are at most 1+floor(log2 b) groups.

For the lower bound put total value 1/i uniformly on block i of size 2^(b−i). Total value is H_b. On the all-clean path consider a wave ending at cumulative slot q. Newly touched proposals from block i, receiving s probes in the wave, have fraction at most (2^s−1)2^(i−q). At i>q/2 at most q touched blocks give total value ≤2. Among earlier blocks at most four receive s≥q/4, and all others contribute at most H_q 2^(−q/4). Thus each wave obtains bounded value. This proof also allows adaptive widths along the clean path.

**Range refinement.** For weights between 1 and W, replace log b in the k≥2 result by log(2+min(b,log W)). For the lower bound restrict the example to the first min(b,1+floor(log2 W)) blocks and rescale. For the upper bound let sequential value be V. If V≥2^b take p=0, else take p=floor(b−log2 V). The first p blocks fit as one initial wave since their individual sizes are at most V. Beyond index p+ceil(log2 W)+3 the total is at most V/4 by the geometric bound. If p≥ceil(log2 W)+3 the intermediate interval alone fits as one wave by index. Take the better of these two options. Otherwise the retained prefix has length O(1+log W) and dyadic grouping applies. Clip all indices at b. The sharper bound is existential, the implementation uses the original grouping for k>2.

## Recruitment before generation

Let K be a matroid of legal tests with rank r. Sequential feasibility is exactly the union of b truncations of K with caps 2^j for j=0,…,b−1. By matroid union the rank on X is

    min over Y⊆X of |X minus Y| + sum_j min(r(Y), 2^j).

The code uses shortest augmenting paths to insert proposals in descending value order. The resulting weighted rank is the integral of unweighted ranks restricted to value thresholds, by greedy optimality. It is monotone submodular. In a random scenario with exogenous available set S, score recruitment X by this weighted rank on X intersect S. Expectation preserves diminishing returns even under dependence. With h recruits, each greedy addition closes at least 1/h of the remaining gap to the best static h-set by submodularity. The guarantee is at least 1−1/e. Under independent output availability, observing successes also preserves diminishing conditional returns. Under dependence, even two mutually exclusive equally likely outputs and a one-slot deadline violate that conditional property. Observing the first absent doubles the second's marginal. The code implements static finite scenarios. Availability must be revealed before testing.

One simultaneous wave breaks the exchange argument. In three rank-one classes of sizes 5,3,3 on five probes, feasible class counts (5,2,2) use words (1,2,3,4,5), (12,34), (13,24), writing sets of bit positions. Counts (4,3,3) use (1,2,3,45), (4,12,35), (5,13,24). Nest memberships in each class. Any addition from the larger portfolio to the smaller forces eight distinct nonempty codes across two classes, needing at least eleven ones in ten slots. Thus augmentation fails. Whether the lightest-word rank inequalities alone suffice remains open here.

## Connections and checks

The sequential argument transfers [Edmonds' partition method](https://upload.wikimedia.org/wikipedia/commons/2/2d/Minimum_partition_of_a_matroid_into_independent_subsets_%28IA_jresv69Bn1-2p67%29.pdf), with [modern matroid partition algorithms](https://arxiv.org/abs/2303.05920), to first-hit blocks. The greedy corollary uses [Nemhauser, Wolsey and Fisher](https://thibaut.horel.org/submodularity/papers/nemhauser1978.pdf). Compare [adaptive submodularity](https://www.cs.cmu.edu/afs/cs.cmu.edu/Web/People/dgolovin/papers/colt10.pdf) and [limited-stage group testing](https://arxiv.org/pdf/1902.06002). The contribution claimed here is a model-specific transfer and round tradeoff, with no priority claim.

Sol batch_exchange supplied the nonexchange example. Sol round_gap confirmed the asymptotic argument, derived the sharp obstruction and a 2/3 guarantee, then checked the lead's 5/7 proof including a repaired tail case. Exhausting sorted sizes through five probes gave worst fractions 1,1,5/6,10/13,20/27. The obstruction matched through b=16. Across five-element binary representations, 59,136 rank checks, 295,680 diminishing-return comparisons and 5,544 recruitment prefixes passed. Another 29,750 constructed diagnoses passed. Eight Python tests overall, native syntax and scoped cargo fmt passed. No Rust tests selected. Unknown inference costs. No empirical calibration of agent quality.

Python 3.13.12, clean 2bb27f6 CLI/MCP on d6036f206787580a4b0f6d8548b43e1579589ecf. Saved 34c76b7a173b0f44ad4174253f1e0982dd184fd508d20fb987f51208d9a9aaf3 from d6014326d1db1835a2808908e8b09677007806c52e705b6463186d8a3de4e6c6. Under research/foundations see allocation.py, test_allocation.py and ALLOCATION.md. In Experiments/F12-allocation check manifest e8b9049108969e1edc937fd2ffc38c98e239c34b8de6d210c42c518b052c1d96 and use pipe failure propagation.

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B test_allocation.py -v
    python3.13 -B ratio.py | diff - ratio.txt
    python3.13 -B check.py | diff - check.txt

Next challenge. Can verification information and generation uncertainty be separated when attempts share hidden prerequisites and visible failures erase labels?
