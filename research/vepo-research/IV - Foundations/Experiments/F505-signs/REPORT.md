# A certified counterexample at 24 replies

Saved d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 23949f727110ba78589230a5fd8ac5c688d9daebb5e2d07cc15d23f7e4446582. In F501 the F504 larger-root equalizer is a sharp dual for every even h from two through 22. At 24 its bound on information is strictly above optimum. This rules out the particular equalizer, not all designs that stop at ties. The result combines [support equality in optimal design](https://arxiv.org/pdf/0911.3801) with a constructive triangular test.

## Necessity and sufficiency

For even h write μ_r=E f(|S_r|), F=f(|S_h|)−μ_h, and α=E[F(S_h²−h)/2]/binom(h,2). A score Y unbiased for x² has E Y F=α at the fair law by F501. If every shifted conditional variance at a prefix with r steps left is at least r, then M_T=E(F | stopped log) satisfies E M_T²≤E T by total variance. Thus E T E Y²≥α², or information ≤1/α². Suppose α>0, all roots are increasing, and all nontie prefixes before the end have strict conditional variance slack.

Equality requires stopping only at ties before h and Y proportional to M_T. We can assume T≥1 by F501. Put p_t(s)=Pr(S_t=s) for signed s, w_t=Pr(T=t) for even t<h, and

    A_t=p_t(0)−Σ_{u<t} w_u p_{t−u}(0).

Use even positive stopping times in every sum. Necessarily 0≤w_t≤A_t. Conversely at each tie a coin with probability w_t/A_t realizes such masses, skipping zero available mass. These constraints apply without symmetry assumptions since the hypothetical suffix of any earlier stop is independent. Conditional on a tied prefix the expected F is μ_{h−t}−μ_h, independent of the history.

For s=h,h−2,…,2 enforce

    p_h(s)[f(s)−μ_h−c(s²−h)] = Σ_{t≤h−s} w_t p_{h−t}(s)[f(s)−μ_{h−t}].

Indeed the left side before the quadratic correction is the signed-margin contribution of the full payoff. The right subtracts the amounts lost by replacing terminal values on stopped paths with tied conditional means. The equation gives exactly the necessary conditional projection of M_T onto the full count. The signed contributions at −s agree by symmetry of every suffix from a tie, even for asymmetric stopping. At zero the equation follows by centering. The first equation fixes c=(f(h)−μ_h)/(h²−h). Each following equation has one new variable with strictly positive coefficient p_s(s)(f(s)−μ_s). This determines all masses uniquely.

If feasible, Y=M_T/[c h(h−1)] is unbiased by the displayed projection and attains equality. Infeasibility gives a strict gap since the optimum is attained by the finite mixture formulation in F501. More explicitly the infimum over nuisance directions of continuous linear functions of tree weights is upper semicontinuous on the compact simplex. Sol signs505 independently derived the test as an identity in 1−x².

## Exact enclosures

Python3.13.12 -B offline.py reproduces first.txt. Every endpoint is represented on a grid of denominator 10^160. Addition and subtraction are exact there. Products round outwards over all four endpoints, positive reciprocals use integer floor and ceiling, and a positive square root uses integer square root and its successor. The dyadic probabilities are exact. The argument uses equality at shifts zero by the symbolic root formula, checks increasing roots and strictly positive variance slack at every other prefix, then certifies all signed feasibility margins. No test of approximate equality is used.

Output endpoints are in billionths. At 22 the optimal information lies in [11.978609115,11.978609116]. At 24 the candidate information bound lies in [13.120851529,13.120851530]. The required mass w₁₄ lies in [−0.006827586,−0.006827585]. Even the formal remaining availability A₁₆−w₁₆ is negative. Charged 79144 interval operations including replay. Inference unknown. Next determine whether this discrete failure survives the large-horizon limit.
