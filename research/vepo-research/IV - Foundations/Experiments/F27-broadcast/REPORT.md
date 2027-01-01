# How many bits should an investigation update contain?

In the anonymous model, a compressed list of unfinished tasks attains the optimal two-wave success threshold. Even lossy messages and deliberately unequal early allocations cannot save either of the first two terms in its size in the following regime.

There are h tasks, with an independent uniform hidden r-subset required, h≥r→∞. In each of two waves workers draw one task each independently from a common distribution. The first length and distribution are unrestricted ex ante. After observing attempts a controller sends a B-bit public message selecting one of at most 2^B second distributions. A hard total worker cap applies on every trajectory. Unused second workers may always be added. Public randomization independent of the target can be conditioned on. No free timing, list access, worker IDs or outcome information beyond this message. Count logical broadcast length once, ignoring transport, access costs and the cost of aggregating attempts.

Let L=ln r, l=ln L, s=h/L. Use m=floor(h(l+c)) workers for fixed c≥1. Let v∈(0,1] solve v−ln v=c. For any fixed target probability p strictly between zero and one, the minimum fixed-length message satisfies

    B ln 2 = s v (l − ln v + 1 + o(1)).

This holds uniformly for h≥r. The leading term is sublinear in h. The second term includes the unit from the entropy of sparse sets. The same expression with v=1 holds at m/h=C₂(L+z)+o(1/L) for any fixed z and fixed p strictly below exp(−exp(−z)), with C₂ defined in F26. That places the bit result inside the sharp work transition. No claim at exact equality of limiting probabilities.

The uniform construction covers each particular r-subset with the same probability, using a symmetric overflow policy. The lower bound follows already for the average subset. Thus the same guarantee is sharp for the F26 bundle-valued objective. A task paying only jointly with r−1 others is allowed. This gives one reason to record attempted work independently from successful work.

## Construction

Take first load l−ln v per task and use the rest, v per original task up to rounding, for wave two. A uniform first wave leaves s v(1+O(l/h)) tasks unseen in expectation. The variance is at most the mean by pairwise negative covariance. Allow an overflow flag and encode every missed set of size at most ceil(s(v+L^(−2))) by size and combinatorial rank, as in [Cover's enumerative source encoding](https://isl.stanford.edu/~cover/papers/transIT/0073cove.pdf). Overflow has probability o(1). The log count is s v(l−ln v+1)+o(s) by the factorial estimate for binomial coefficients and the sum bounded by its largest term times h+1. Use uniform draws among misses. Even at the cap their load is ≥L−o(1), so the expected number of missed target tasks on nonoverflow is O(1/L). Success tends to one.

At the sharper work transition, use F26's two predetermined lengths with a slightly smaller fixed z' still giving probability above p. Its first load x solves x+exp(x)−1=L+z'. Thus exp(−x)=1/(L+O(l)). A cap s(1+O(l/L)) with a sufficiently large constant absorbs the mean shift and the same small fluctuations. This changes the log count by o(s). Code length rounding is negligible.

## Converse

It suffices to bound deterministic protocol choices before the draws, since independent public coins can be fixed for average success. Enlarge the two sample counts to independent Poisson variables of means equal to the original lengths plus h^(2/3) each. Except with vanishing probability both include the original draws by variance bounds. Use the first-wave prefix to send the original message and count all the extra draws toward coverage. If a prefix is too short send any valid message. The first miss indicators are now independent with probabilities u_i=exp(−a_i), where a_i are task rates with mean a=l+d. Independent Poisson counts follow by expanding the multinomial probability. Write b for the enlarged second-wave cost per original task. Then a+b=l+c+O(h^(−1/3)). In the sharp transition variant c=1 with an additional O(l/L) error, by the expression for x above.

For a message, call the second-wave tasks with rate at least L−√L heavy. Their number is at most K=s b/(1−1/√L). Except on events contributing vanishing success, the first miss set M has at most t=s exp(−√L/2) members outside this heavy set. Indeed if more than t remain outside, each independently survives the second wave with probability at least exp(−L+√L). The final uncovered count Z has mean at least (h/r) exp(√L/2)/L there and variance at most its mean. Equivalently the probability that the independent r-subset avoids Z uncovered tasks is at most exp(−rZ/h) conditional on Z. Averaging this bound gives vanishing success. The message may depend on all first-wave observations.

The mean μ=sum u_i satisfies μ≥s exp(−d) by Jensen. With probability tending to one the first miss count differs from μ by at most h^(2/3). Positive success thus forces μ≤K+t+h^(2/3). It follows first that d stays bounded, since exp(−d) cannot be bounded by a constant multiple of c−d+o(1) if d tends to negative infinity. Then

    exp(−d)+d ≤ c+O(1/√L+l/L+L h^(−1/3)).

It follows that exp(−d)≥v−o(1/l). At c>1 use the nonzero derivative at the larger d root. At c=1 the quadratic minimum gives an O(L^(−1/4)) bound on |d|. All errors here are uniform in h.

**Typical miss probabilities.** Put H(x)=−x ln x−(1−x)ln(1−x) with zero terms interpreted by continuity. The negative log probability of M has expectation sum H(u_i) and variance O(h), since x(1−x) ln²((1−x)/x) is bounded. A typical set therefore has negative log probability within h^(2/3) of this expectation. For f(x)=H(exp(−x)), the tangent at a lies below f on x≥1 for large r. Indeed f''(x)=exp(−x)(ln(exp(x)−1)−1/(1−exp(−x))) is positive for x≥2. On [1,2] the tangent is O(l²/L) while f has positive minimum. Only O(s) coordinates have a_i<1 by μ=O(s). Losing their tangent contributions costs o(s). Summing the tangent over all coordinates cancels the linear deviations and yields

    sum H(u_i) ≥ h f(a)−o(s) = s exp(−d)(l+d+1)−o(s).

**How many typical sets can one message handle?** The outside choices cost at most ln sum_{j≤t} binom(h,j)=o(s). For inside choices K ln 2=O(s) is a first bound. On any subsequence where exp(−d) stays strictly above v by a fixed positive amount, the surplus in the typical negative log probability dominates this O(s). Otherwise take a further subsequence with exp(−d)→v. Then b→v, K=(v+o(1))s and the miss count on a typical served set is at least (v−o(1))s. At most o(s) heavy members are omitted, so the inside log count is also o(s). Since exp(−d)≥v−o(1/l), the typical negative log probability is at least s v(l−ln v+1)−o(s) in this case. Multiplying the maximal mass served by one message by 2^B must cover positive probability. This proves the bound on every subsequence. It does not require a deterministic function from M to a message.

## Checks and limits

On h=r=3 with five workers and a probability grid of sixths, a uniform first wave is suboptimal under tight communication limits. With one possible message its best success is 50/81. With two it is 389/486. Both unrestricted-first grid optima equal 7/8. Allocate one worker deterministically to one task then use four independent fair draws over the remaining two. Full feedback on the grid attains 26/27 with uniform first draws. Thus F26's finite equalization rule cannot simply be carried through the broadcast restriction. The finite optima here are grid results.

Fresh Sol bits_challenge independently proved the leading term via Poissonization. A second Sol entropy_audit checked the stronger argument, emphasizing the quadratic-root precision at c=1. code.py checks all 8190 subsets through 12 positions by rank round trips and the sparse binomial asymptotic separately, with 108810 aggregate cases of 120000. Python 3.13.12, clean 2bb27f6, base d6036f206787580a4b0f6d8548b43e1579589ecf, unchanged Delta 60c0ad3778275fc9bb6d3c1d26f4b557dfcf8cacf7ba3ab150030a6e8757d594. Manifest 9b447a0e8ddeddb18094e95d9dcf71cb5eb71a5598f5164a25c5d99aef720097. Replay python3.13 -B code.py. No timing, native changes or measured inference costs.

What is the full work-versus-message curve when feedback is much cheaper than a list of all misses?

