# The advantage persists under exact unbiasedness

Saved d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4be8a3aba3580c0231d9abe40fba018787a437745287bdefb1b8cd391c80f316. Use unverified F499 logs and require a score with expectation x² for every advantage x, hence any mixture. Minimize expected number of replies times variance at fair accuracy. This is the cost of averaging with independently repeated tasks in the large budget limit. For full h replies the product is 2/(h−1). A randomized adaptive rule improves it by a constant fraction as h grows. This concerns a specific calibration quantity, with no claim to preserve all future valuations.

## A two-batch estimator

Write B=binom(h,2), U=(S_h²−h)/(2B), V=(S_t²−t)/(2B) for a pilot of t replies, m=h−t. Since every pair has expected product x², U is unbiased. Given the pilot, stop with probability p<1 and return V. Otherwise finish and return (U−pV)/(1−p). Averaging over the stopping coin conditional on any complete reply string recovers U. Thus arbitrary dependence of p on pilot replies is permissible. The statistic uses the pilot even on continuing paths, or can be averaged within stopped-total strata as in F491.

At fair accuracy V is the conditional mean of U. The remaining conditional variance is (m S_t²+binom(m,2))/B². The cost and variance relative to full logging are therefore

    1 − (m/h) E p,   1 + E [p/(1−p) · (m S_t²+binom(m,2))/B].

Take t=floor(h/2) and p=1/10 on S_t²≤t/4, zero otherwise. With q the standard normal probability of [−1/2,1/2], the limiting upper bound on the product is (1−q/20)(1+q/24)<1. Sol nuisance501 independently found this witness. Thus the F500 directional gain survives in part when all other even moments must be treated as unknown.

## A finite game for the exact optimum

Let P be the normalized fair pair sum √B U and f range over all centered even functions of S_h with E f P=1. For each deterministic positive-length stopping tree T define

    Q_T(f)=E[E(f | stopped prefix)²]/E T.

The optimal cost-variance product relative to full logging is exactly

    1 / (h min_f max_T Q_T(f)).

Indeed F499 gives the constraint K* g=P for the scaled score. By elementary least squares, the reciprocal minimum squared norm of g is min_{E f P=1} ‖K f‖², including zero if the constraint is infeasible. This follows by projecting K P orthogonally off the image of all nuisance directions. When randomizing over recorded trees, squared norms add in expectation. Divide by mean cost to obtain a convex combination of Q_T with weights proportional to tree probabilities times expected lengths. Any such weights can be achieved by inverse weighting, and zero-length trees supply no information. By finite-dimensional convex minimax interchange the maximum over mixtures and minimum over f, using compactness of the simplex, convexity in f and linearity in weights. The full tree ensures coercivity of the outer maximum. Compressing records to totals is lossless by the uniform-within-stratum argument with known path randomization weights. This specializes [c-optimal design](https://arxiv.org/abs/0911.3801) to adaptive observation trees.

## Finite evidence

Python3.13.12 -B offline.py reproduces first.txt. All pilot lengths, central cutoffs and stopping tenths at selected h through 256. At h=4 a two-reply pilot, stopping half the time on ties, gives relative product 91/96. At h=256 the best tested pilot is 182 with stopping probability .4 inside margin six, relative product 0.98389823. These are upper bounds for specified procedures. Charged 442040 cells including replay. Inference unknown. Next obtain sharp values by certifying both sides of the finite game.
