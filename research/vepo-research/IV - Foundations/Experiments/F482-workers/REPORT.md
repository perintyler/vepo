# How many independent forecasters can a placement decision use?

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 9564869486d2755c5f146e0f8be748bcf76da95558081bb5a3778c0e5588d09a. Work in F481 with 0<p<1 and gU>gV+q. The decision with full information genuinely changes. Each worker returns a binary forecast, correct with fixed probability θ in (1/2,1) conditional on either world, independently given the world. Charge one per worker in verification-read units. Let T=2 ln n, I=−ln(2√(θ(1−θ))), D=(2θ−1) ln(θ/(1−θ)). Subtract the expected finite-n optimum that knows the world.

* Every cost-minimizing single parallel batch has size (T−½ ln T)/I + O(1). The minimum excess including worker cost has the same expansion.
* Allowing answers one by one with adaptive stopping gives minimum expected excess T/D + O(1). This prices total observations, excluding latency.

The exponents are the classical [Chernoff](https://statistics.stanford.edu/technical-reports/measure-asymptotic-efficiency-tests-hypothesis-based-sum-observations) and [Wald–Wolfowitz](https://www.barkerstats.com/PDFs/COVID/%24AllfilesMax/perm_Wald_SPRT_Optimality.pdf) testing rates. The contribution here is the reduction of the finite software decision to testing, with uniform control even for rare transcripts. This permits a growing information budget without assuming F481's leading formulas are exact to single-read precision.

## From exact layouts to error

For each admissible layout x use an optimal verification policy at each supplied count pattern. This is a simultaneous choice across all windows and both worlds since the compatible states are determined by the counts. Let r_i(x) be the excess over world i's exact optimum. Then min_x(r_0+r_1)=Θ(n²) by F481 at equal prior and at the two endpoints. A correction to a subset of an event has the same admissibility conditions as before. Either world's exact optimizer costs O(n²) in both worlds. Indeed on common windows at most three site bits change. Newly mixed groups can be read directly and groups that are no longer mixed can be simulated using fixed representative states, with pair questions reduced to direct reads. Thus the optimal conditional cost increases by at most six per common window. The extra O(n) windows cost at most 2n each. The same argument works in reverse.

For unnormalized transcript weights w_0,w_1 the optimal regret contribution is bounded below by min(w_0,w_1) min_x(r_0+r_1). Choosing the higher-weight world's perfect-information winner gives a constant times n² min(w_0,w_1) as an upper bound. Summing yields uniform comparability with n² times the optimal world-classification error. The constants do not depend on how forecasts were acquired.

## Fixed width

For k forecasts the likelihood threshold is within a fixed number of votes of k/2. Stirling's formula gives mass Θ(exp(−Ik)/√(k+1)) there, and successive tail masses decrease at least geometrically for large k. Thus the same estimate holds for optimal classification error. At the displayed width rounded to an integer, decision regret is bounded. Extra width greater than a constant loses on worker price. Reducing by d below the reference increases the lower bound exponentially in d, beating the saving d. Sol workers482 independently obtained the argument. Perfect forecasts would instead need just one worker eventually.

## Stopping

For the upper bound stop when the cumulative log likelihood ratio reaches either ±T, with overshoot bounded by one step. Each error is at most exp(−T) by comparing transcript probabilities. The bounded independent increments have mean ±D, so the expected sizes are at most (T+O(1))/D by summing the drift up to the stopped time. Finite expectation follows from the geometric chance of crossing in a sufficiently long block.

For a competing stopped transcript let e be the error of its Bayes classification. Restrict to expected objective O(T) by the upper bound. Then e=O(T exp(−T)) by the uniform comparison. Each conditional error is bounded by e divided by the corresponding fixed prior. Expected sample size in each world times D equals its transcript divergence from the other by the same stopped drift identity. Coarsening to the final decision gives at least ln(1/e)−O(1), using bounded binary entropy and e ln(1/e)=O(1). Minimizing ln(1/e)/D + c n² e for any fixed positive lower comparison constant c gives T/D−O(1). Randomized policies can include independent random choices with zero log likelihood contribution.

## Check

Python3.13.12 -B offline.py reproduces first.txt. Exact finite binomial sums for the two leading F481 action costs, equal prior, θ=3/4. A single forecast leaves leading regret 7/48 unchanged while two lower it to 77/768. With symmetric losses an even vote exactly matches the preceding odd vote. At n=2^36 in the two-action surrogate the minimizing batch has 308 forecasts; the sequential control uses threshold 46 in net votes. Its error is 1/(1+3^46) from the two terminal likelihoods, and its expected size is twice the threshold times one minus twice the error. These are tests of the model, not estimates of actual worker accuracy. 277434 terms including replay. Inference unknown. Next ask how much feedback suffices to attain the sequential leading rate.
