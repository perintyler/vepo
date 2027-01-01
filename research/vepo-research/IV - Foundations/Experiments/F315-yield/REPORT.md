# Sharp thinning and the attainable scale of deferral

Saved 844511ba1d54bac9ff7a8d0b429b670d27a3e901d0be2c5b864731f31c9a98cb, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 84bb4e7c956301069a6638344f125165e26c2dc77304e384e04d8cb4223ab435.

For a monotone predicate f with every minimal positive witness of size at most w≥1, pilot and future rows are independent copies of product Bernoulli inputs with activation probabilities p_i. Let T=Σ p_i. Omit S, retaining each active pilot coordinate independently with probability α in [0,1]. The exact supremum of expected ambiguity over all such problems is

    1−(1−α)^w.

Indeed the two extreme completion vectors of a fresh X have product laws with marginals l_i=p_i(1−αp_i) and h_i=p_i(1+α(1−p_i)). Expected ambiguity equals the difference of the two positive probabilities, independent of which coupling realizes it. Sample the upper vector first. Retain each active bit independently at rate l_i/h_i≥1−α to realize the lower vector. On any positive upper vector choose a minimum witness. It survives with probability at least (1−α)^w. This proves the bound and, more precisely, replaces it by the expectation over positive upper vectors of one minus the largest product of retention rates over witnesses, counting negatives as zero. A single AND of w bits with p approaching one approaches equality.

## Fixed omission budgets

For each w≥2 there are problems with arbitrarily large T for which every fixed choice of k omissions has ambiguity at least

    (1/4)(1−exp(−kw/T)) ≥ (1/8) min(1,kw/T)

simultaneously for every k. Use the [tribes construction of Ben-Or and Linial](https://www.cs.cmu.edu/~odonnell/boolean-analysis/lecture14.pdf) with m≥2^w disjoint w-input ANDs under an OR, common p=m^(−1/w)≤1/2. Thus T=mwp. For omissions r_j in each term the chance that all untouched terms fail is at least (1−1/m)^m≥1/4. Each touched term independently retains the possibility of success with probability p^(w−r_j)≥r_j p^(w−1)=r_j w/T. If any such term can succeed and all untouched terms fail the decision remains open. The exponential bound follows. Randomized policies using independent history inherit it by conditioning on their chosen set. Sol yield315 supplied the same arbitrary-omission estimate and a separate collision bound for uniform omissions.

Thus for small ε the order εT/w in F313 cannot improve in general even with known priors and unlimited computation. This statement concerns a family for each width. It does not assert a two-parameter lower bound for every prescribed T,w, nor an individual optimality guarantee. For w=1 a wide OR of very likely bits may be trivial. The F311 fixed-budget upper bound is of the same order up to constants and saturation.

## Checks

Python3.13 -B offline.py reproduces first.txt. Verified the product difference identity and bound on all 127 nonempty families of nonempty three-bit terms for three prior vectors and four thinning rates. AND with p=.999 achieved .8734996 at α=.5 versus supremum .875. All integer omission histograms checked exactly on five block sizes through width four. First pass 119164 units plus one replay reserved within 1500000. Inference unknown. Next isolate what can be guaranteed solely by symmetry of a workload.
