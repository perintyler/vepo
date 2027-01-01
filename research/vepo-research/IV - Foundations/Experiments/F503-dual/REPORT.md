# A certifying game solver for calibration design

Saved d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 61aaf20e968fbf9ac6fa773e751b92e5d5eba73c1a51eb7424509ccb60138bc1. F501 unverified setting. Write v for the reciprocal of the best fair cost-variance product for estimating x² unbiasedly. We compute two-sided bounds from two finite objects, a weighted family of stopping trees and a vector of nuisance coefficients. Exact arithmetic proves each bound even when convergence is incomplete.

At a prefix with t signs of which j are positive form vector u(t,j) of positive even coefficients of (1+z)^j(1−z)^(t−j), zero padded through h. It contains the stopped conditional expectations of the full elementary symmetric sums. For tree T let

    M_T = E[u(T) u(T)ᵀ]/E T.

By F501 with the unnormalized pair coefficient fixed to one,

    v = min_{y₁=1} max_T yᵀ M_T y = max_M min_{y₁=1} yᵀ M y,

where M ranges over mixtures. The reciprocal normalization here already accounts for the norm of the pair sum. Each full-tree diagonal entry is binom(h,2i)/h. This makes a positive weight on that tree sufficient to invert the nuisance block.

## Algorithm

Start at the full tree. Minimize the mixture quadratic under y₁=1 by elimination, giving a lower bound. For this y, maximize over all stopping rules by pricing each reply at λ and stopping for reward (uᵀy)². The fair continuation distribution and immediate reward depend only on t and j. Backward induction therefore evaluates the net optimum over arbitrary rules. Start λ at the mixture lower bound. On positive net payoff, replace λ by the maximizing rule's reward divided by expected length. This strictly increases among finitely many ratios. At zero net, the current λ is a certified upper bound. Maintain the best lower and upper over iterations.

At iteration i starting from zero take a [Frank–Wolfe](https://proceedings.mlr.press/v28/jaggi13.html) step 2/(i+3) toward this best response. The gradient of the optimized lower objective at a positive definite mixture is yyᵀ by differentiating at the constrained minimum. The step keeps positive full-tree mass. We rely only on the explicit final gaps. No convergence rate near singular mixtures is assumed.

Sol dual503 proved finite termination of a theoretical alternative. Exactly minimize the maximum over the active trees beginning with the full tree. If the net oracle finds a violation its tree is new. Otherwise zero belongs to the convex hull of active gradients restricted to the affine tangent space. Weights witnessing this make the restricted solution minimize the mixture quadratic and certify equality. This does not supply an efficient exact solver for the restricted problem.

## Results

Python3.13.12 -B offline.py reproduces first.txt. h=4 through 16 include 64 iterations except 48 at 16. The exact h=4 interval contains the F502 irrational value by squared integer comparison. At 16 only 14 cached matrices suffice for information between 8.5483308 and 8.5522235, compared with 7.5 for full logging. Relative gap below 0.00046. No sampling or timing claims. Charged 856152 cells including replay. Inference unknown. Next ask what property of the near-optimal trees permits this compression and whether it is structural.
