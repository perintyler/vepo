# A single-investigation price determines the exponential success rate

Saved e08e828670dce2caf41ca603853721bf2383dea2568079f44330dce30148250a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence da06b88b8f217c039f0d41a20e6027d52bfd102c3081ab1efe4680cdfb4c1f08. Independent copies of a finite problem, local observations, exact joint success. Initially take F368 equality probes. More generally allow any finite local decision tree with a stop action of positive success at the start and nonnegative bounded integer probe costs. Allow interleaving, full feedback and randomization. The global budget is floor(nc) on every realization.

For a single copy let f(λ) be the maximum over local policies of expected exp(−λ cost) times the success indicator. Let S_n be optimal joint success. Then for c>0,

    log S_n = n inf_{λ≥0} [λc + log f(λ)] + O(log(n+1)).

At c=0 use only zero-cost actions and take the infinite-price limit. In particular the rate vanishes as soon as the mean cost of a minimum-mean certain local solution is affordable, if such solutions exist. Below that mean it is strictly negative by the right derivative at zero.

## Proof

Maintain the product of optimal conditional local discounted values multiplied by the discount on cost already spent. This is a supermartingale by the single-copy Bellman inequality. Given a joint history with policy randomness fixed, untouched uncertainty remains independent across copies since queries are local. At termination the product bounds discounted success in expectation. Removing the discount costs at most exp(λnc), proving the upper bound for every λ. This builds on the product-potential method in [Drucker's direct product theorems](https://arxiv.org/pdf/1005.0644). Here the distribution and entire local price curve are given and the goal is a matching asymptotic exponent.

The maximum is over finitely many deterministic policies. Each log discounted value with positive success is convex with derivative minus mean cost under its successful distribution tilted by exp(−λ cost). At a positive minimizing λ the active means bracket c, so randomize independently per copy between two active policies to match c. Because their values agree, the mixing weights are unchanged under tilting. At a zero minimizer choose an active policy of mean ≤c. A minimizer exists for c>0 by the positive cost-free option.

Under this tilted product law the costs are iid on a fixed finite support. Round the expected counts of all support points except the smallest down to integers and put the remainder at the smallest. Total cost is within O(1) below its mean and satisfies the budget. Its probability is at least inverse polynomial in n by the multinomial formula and Stirling bounds, with the one-point case immediate. Undoing the tilt on this event multiplies by f(λ)^n times exp(λ times total cost). This gives the lower bound. Run independently planned copies and abort before exceeding the cap. This preserves every counted successful realization. Randomization can be fixed by averaging. Sol tilt372 also derived the limiting lower bound via deterministic mixing at a slightly smaller budget and concentration.

## Why the multiplier matters

At weights (8,3,3), c=1 and z=exp(−λ)=2/3, unnormalized local values for guessing, one probe and full solution are 8, 11z and 8z+6z². Leading tests maximize discounted mass by assigning higher weights to earlier successes. The first and last values tie at 8, with tilted means 0 and 4/3. Thus joint optimal mass is ≤12^n, before dividing by 14^n.

Fixing 3n/4 full solutions and guessing the rest for n divisible by four gives Θ(12^n/√n) successful mass when counting only executions within budget. Under tilt the excess over 3n/4 probes is binomial with success parameter 1/3. The atom at its mean gives the lower bound, and geometric discount of earlier atoms gives the upper. If over budget, abstain for this comparison.

Instead complete each ternary in turn until budget n, guessing remaining leaders. After a miss the remaining binary has maximal ratio one, so can always be prioritized by the F369 exchange induction, even when other ratios rise. This order is optimal here. Relative to the price upper bound the recurrence in remaining budget q≤number of fresh copies is R_q=(2R_(q−1)+R_(q−2))/3 with R_0=1 and R_1=11/12. Thus R_n=15/16+(−1/3)^n/16. This separates the exact probability of the two specified strategies despite matching exponential rates.

## Validation

Python3.13.12 -B offline.py reproduces first.txt. Exact mass checks through 256 copies at multiples of four, full leading-probe Bellman search through twenty. Ratios rounded only for display. 55724 units including replay. Inference unknown. Next price each communication round separately and identify which architectures convert extra workers into a higher success threshold.
