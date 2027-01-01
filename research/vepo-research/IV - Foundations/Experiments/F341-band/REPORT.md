# Seeing the records removes the entire stability penalty

Saved 5ecf57e51508caa21844b267bed53d6b691fbe62a86ce7f9403e57858fec0bf6, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence effc2b5d443ccd2caa0866bf74ff2198589a16620375f3190610c48958e51ca5. Use F340 with m ordinary bits, one special bit, r=floor(m/2), threshold above r and p=C(m,r)/2^m. Only the m population views omitting one ordinary bit each are bounded within ε total variation of uniform. Compare [randomized regret](https://arxiv.org/abs/1401.7043) with two different information sets.

* If the learner knows just the tolerance, minimax excess unresolved probability is p/2 + Θ(min(p, ε√m/log m)+ε) for sufficiently large m, 0≤ε≤1.
* If the learner observes those exact views, the worst conditional minimax excess equals p/2 for every ε. This part also holds at arbitrary r between 0 and m, using the corresponding p, and all m≥1.

The benchmark in both cases is the best policy with the entire true workload law. Randomization is private.

## Tolerance only

F340 proves the upper bound for ε up to log(m)/m. For larger ε, ordinary omission costs at most p+ε. In any ordinary omission view the event of r successes among all ordinary bits implies either r or r−1 on the m−1 observed ones. Its probability is at most 2p+ε by Pascal's identity. The nominal mixed policy thus suffices across the range.

For the lower bound use F340's group family and notation. Let f_j be the fraction with F=1 at ordinary weight j, f=f_r. With probability α=1/(2−λf/2) select the F340 perturbed law with uniformly permuted ordinary labels. Otherwise select density 1−χ, which permits zero cost by special omission. The informed expected cost is at most αp(1−λg/2). The learner sees the same tolerance for every law. Its expected cost equals its cost on the averaged law.

Sol band341 verified the key calibration. On each unresolved edge omitting the special bit, mean endpoint density is α(2−λf/2)=1. For an ordinary omission with z=0 it is one. At z=1 it is 1−αλ(f_r−f_(r−1))/2. The difference is at most fw/r, by deleting one random success from a uniform middle pattern. A surviving complete group witnesses membership, and a fixed such group is hit with probability w/r. Every tree thus costs at least p[1−αλ(f_r−f_(r−1))/2]. Subtracting informed cost leaves at least

    p/2 + αλp [2g−f−2(f_r−f_(r−1))]/4.

The bracket stays positive and bounded away from zero by F340, as w/r tends to zero. This gives the first term beyond nominal for all ε.

For the other term put mass ε on a uniformly chosen single rank-r vertex and the remainder on the uniform law. Each selected law satisfies every view bound. The informed planner omits a success there and has cost (1−ε)p, for r≥1. The learner's tree leaves C(m,r) ambiguous lower endpoints among C(m+1,r) possible vertices. Its expected excess is at least ε(m+1−r)/(m+1). This exceeds nominal by Ω(ε) for ε≥2p. For smaller ε the first term suffices up to absolute factors. These lower bounds use priors only to certify a worst law against each randomized planner.

## Exact known views

By cube edge sums as in F332, compatible laws affect costs only through the expectation of χ, an interval of width at most two. The slope of a tree's cost in that coordinate is its number of ambiguous special edges divided by 2^m, between 0 and p. Full parity cancels. Thus the lower envelope of costs has slope range at most p. Its deviation above the chord at fraction t between endpoints is at most width times t(1−t)p. Indeed compare the left and right secant slopes. F332's two-policy equalization attains the maximum chord deviation, bounded by p/2. The uniform logs are admissible and force equality by F334. This proof does not rely on a bound on the actual deviation of the known tables.

## Checks

Use PYTHONPATH="$PWD/research/foundations" python3.13 -B -P with this folder's offline.py, compare first.txt. Seven small and intermediate sizes checked by inclusion-exclusion and exact count-state dynamic programming on the averaged prior, with strictly positive excess over nominal. The prior calibration uses λ=1. Printed relative gaps are rounded after exact comparisons. F333's full envelope planner also tested 80 threshold cases through six bits with uniform and fixed-seed integer populations. 796315 units per pass including conservative allowance for the small planner calls. One replay reserved. Inference unknown. Next quantify the number of samples needed to learn an adaptive planner even given complete historical outcomes.
