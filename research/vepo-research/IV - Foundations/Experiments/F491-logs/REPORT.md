# What can be recovered from stopped logs?

Saved e314685c2c9f8593a6ed93350efe778a7121421b828cdf80458c1f3bf072b640, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 65effde603ddab6f0902cd1b3480ecffb4cea36a77099fec9fb8b67601fbb56d. Keep F488's equal prior and arbitrary shared accuracy q=(1+x)/2. A known deterministic rule asks batches based on earlier counts. Let h be its longest reachable path. Observe only total replies n and total yes k, optionally also the eventual truth.

The population law of these logs identifies exactly the same functionals of the accuracy distribution as full h-panels with the same label convention. A single stopped observation can nevertheless be strictly less informative. In the sense of [Blackwell comparison](https://www.econ2.jhu.edu/people/karni/blackwell%27stheorem3_20.pdf), a reverse simulation exists with labels iff no path stops early. Without labels it exists iff every early stop has n=h−1 and 2k=n.

This is related to binomial sufficiency and [sequential unbiased estimation](https://www.mathnet.ru/links/f4693468c26e5d01ff6fcc74846e40cf/tvp2849.pdf). The questions here concern pricing other rules under an unknown mixing distribution, and the precise exception when labels are hidden.

## Population law

Expand each batch into ordered replies ignoring internal prefixes for decisions. Conditional on a final pair (n,k) all compatible leaves have equal weight, at every q and either truth. Hence one can recover the full stopped record by uniform sampling within each stratum. In particular any reachable prefix probability is a linear combination of the stratum probabilities.

Pick one deepest leaf. Conditional on truth yes, its d-prefix probability is q^j(1−q)^(d−j) if the prefix contains j affirmative replies. This polynomial has exact degree d. These h+1 probabilities span all polynomials through degree h. Without truth, average this expression with its reflection about q=1/2. The degree is preserved for every even d, spanning the reflection-invariant subspace. Every stopped outcome has likelihood in the corresponding space. F488 gives precisely the same spaces for complete panels. Thus equality of log laws is equivalent to equality of panel laws. Sol logs491 independently obtained this proof. Discarding the length can break the result. Stopping on the first yes or at three gives only a zero or one total yes count. Even with labels this supplies at most the span of 1,q³,(1−q)³, missing one dimension.

## Single observation

A full panel simulates any rule. Compare fixed q>1/2 and q=1/2 with q<1. A reverse simulation would preserve divergence by data processing both ways. For a deterministic coarsening this requires a constant likelihood ratio over the completions of each stopped record, by strict convexity. Even if a kernel could change the output truth, it could not repair strict divergence loss.

With labels that ratio is strictly increasing in total correct count, conditional on the truth. Without labels the ratio is proportional to cosh((2j−h) ln(q/(1−q))/2) for j yes among h. Thus it is strictly increasing in absolute margin. A prefix missing at least two votes admits three consecutive final counts, which cannot all have the same absolute margin. If exactly one is missing the two absolute margins agree only after a tied prefix. This proves necessity. In the permitted cases simulate uniformly within stopped strata and fill the one missing vote by a fair sign. Both completions have equal likelihood for every q, proving sufficiency.

## Check

Python3.13.12 -B -P corrected.py with the saved research/foundations directory on PYTHONPATH reproduces second.txt. Initial elimination used an iterator over an outdated residual after rebinding. See AMEND.md and first.err. The revised oracle checks all 46 count-based batch rules with horizon at most three including immediate stop, ignoring terminal action choices. Every orientation has full expected rank, and 16 trees allow unlabeled reverse simulation. The F485 purchase has five strata and all five labeled dimensions despite stopping after one reply half the time. At most 58880 initial cells plus 74460 including replay. Inference unknown. Next quantify the finite-sample damage of an exponentially rare deepest path.
