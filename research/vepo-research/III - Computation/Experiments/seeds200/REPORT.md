# Sharp price of sparse representatives

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Extend blind199's opaque, static, mandatory service model to PLAN's weighted rows. Divide costs by B so probing costs one. Native costs u_i>0. Reuse costs αu_i≤r_i<u_i per recipient, with known 0≤α<1, β=1−α. Write w_i=u_i−r_i. Hidden classes are disjoint. A subset of seeds carrying fraction at least ρ>0 of a class's saved weight can each reveal and enable that whole class. Every other probe, including unsupported, says only refusal and leaves the row eligible as a recipient. No benefit from native evaluation beyond serving the row. Independent outputs required. No deadlines. OPT pays native on unsupported and sum r_i + min(1,x) per class of total weight x. Charge every attempt, including failures, and all target work.

## Theorem and scheduler

The sharp expected cost ratio over all finite instances against an oblivious adversary is 1+βM. Put

    H(c,y) = [1−ρ+(y−1)exp(−cy)]/[ρβ+αy]
    h = H(c,1) = (1−ρ)/(ρβ+α)
    k = −log(α h)   (infinite for zero product).

* If k≤h choose c=k and M=h.
* Otherwise take the unique crossing c=max_{y≥1} H(c,y), M=c.

Assign independent exponential clocks of rate w_i (w_i/B with original costs). Probe in increasing order up to c, skipping enabled rows, reuse wherever enabled and finish natively otherwise. Sorting only surviving marks suffices. [Cohen and Kaplan](https://www.cs.tau.ac.il/~haimk/papers/p225-cohen.pdf) use exponential ranks for weighted sampling. [Goemans and Vondrák](https://theory.stanford.edu/~jvondrak/data/stoch_cover.pdf) study adaptive covering by random sets. Here outcomes come from a fixed hidden partition and refusal can occur within a serviceable class. The synthesis is the minimax saddle including that wasted work.

## Upper proof

On unsupported rows and classes with x≤1 expected probe cost is at most c times total w since each clock rings by c with probability at most c w_i. Hence excess ratio ≤βc. On x>1 with seed mass s≥ρx the regret over informed service is

    (x−1)exp(−sc) + sum_nonseed ∫₀ᶜ w_i exp(−(s+w_i)t) dt.

The integral counts a first failed attempt before the first success. Bound the sum by (x−s)∫₀ᶜ exp(−st)dt. The resulting bound decreases in s. Divide by OPT≥1+αx/β and substitute s=ρx=y to get β H(c,y). This integral identity is a small formalization target.

At c=k finite, exp(−k)=αh. Subtract h times the denominator from the numerator. The difference is (y−1)(exp(−ky)−exp(−k)), nonpositive for every y. This proves regime one. In regime two the envelope on y≥1 is continuous for c>0 (the exponential term has a uniformly small tail locally), nonincreasing from infinity to h. For finite k it equals h at k. Thus the crossing occurs below k, with c>h and a finite active y*>1. Indeed for c<k the derivative in y at 1 is positive. For y<1 the same subtraction using h is still nonpositive since exp(−cy)≥αh. The upper bound follows.

## Lower proof including adaptivity

Choose y*=1 in regime one. In regime two choose an active y* at the crossing. In the first regime H(t,1)=h at every cutoff t. In the second, mix unsupported and heavy classes in informed-cost shares λ and 1−λ so that

    λ t + (1−λ)H(t,y*)

has zero derivative at t=c. Such an interior λ exists because H is strictly decreasing in t there. Convexity gives minimum M. Take λ=0 in regime one.

Set x=y*/ρ>1. Make each heavy class b equal rows of weight x/b with ceil(ρb) hidden seeds. Unsupported rows have the same weight. Use r_i=αu_i. For fixed b take arbitrarily many copies with rounded counts attaining the limiting shares and uniformly permute all labels. Even reveal aggregate type counts. Postpone native and reuse, ignore dominated repeat probes, and extend the policy to exhaustion after stopping. Every untried, uncovered label is exchangeable given the transcript. A refusal marks only that label tried. A later success may reveal which previous refusals it covers. By symmetry the extended types and overlaps have the law of scanning a random permutation while skipping already covered labels. More explicitly condition even on the latent types of previously drawn positions in an abstract population, assigning their labels by deferred decisions. Unassigned positions are still uniform. Revealing covered labels assigns them without replacement, preserving uniformity among survivors.

Generate that order with iid clocks of rate x/b. Every prefix cost occurs at a time t. At fixed b normalized excess converges uniformly in t to its expectation as the number of copies grows. For failed counts, successful hits and unsupported attempts separately use bounded independent counts across classes and a finite grid on clock quantiles, extending by monotonicity and continuity. Every prefix dominates the minimum over all cutoffs. Boundedness at fixed b gives convergence in expectation. Thus even adaptive algorithms face at least the minimum expected curve in this limit.

Now let b grow. The exact failed term for one class is (x−s)∫₀ᵗ exp(−(s+x/b)v)dv with s=x ceil(ρb)/b. Convergence to the bound at s=ρx is uniform even at infinity since ρx>0. Unsupported relative excess is β(1−exp(−t x/b))/(x/b), converging to βt on compacts. If λ>0 its monotonicity excludes escape of minimizers to infinity by taking a large fixed cutoff. For λ=0 the heavy convergence suffices. Thus some fixed instance forces arbitrarily close to 1+βM. The many-class limit precedes the fine-row limit.

At α=0 and ρ=1 this recovers the universal blind199 constant. At α=0 and ρ tending to zero the cost ratio is at least 1/ρ. With α=.5 and ρ=.25, h=1.2>k≈.510826, giving 1.6. A single repeated heavy type suffices. The guarantee depends on viable weight. A count fraction alone does not imply a weight fraction.

## Checks and deviation

Replay nice -n 15 python3.13 -B test.py all. Python 3.13.12, one pass with 98124 numerical checks and 131760 complete ticket permutations. The minimum among w iid unit tickets realizes each integer weight. Conditional on the binomial number ringing before cutoff the order is uniform. Six cases matched the integral formula including a single seed among eight rows. Floating evidence only. At α=0,ρ=.001 underflow rounds an interior optimizer to y=1. The analytical theorem covers this case.

Sol independently derived both regimes and a distinct martingale argument with positive unsupported ballast. The review exceeded its paper-only scope by launching an unauthorized numerical grid of up to 35970006 scalar evaluations (6 × 2999 × 1999), above the planned computation bound. Completion and exact cost unknown. Reviewer reports no file I/O and no use of its output. Excluded from evidence. Future paper reviews should receive inputs inline with no tool use. Next test whether guard coverage on actual saved documents forms the required classes and whether scheduling reduces actual calls.
Evidence manifest SHA-256 7cf6c70a6d6586b3118e6c45bb55327b8dc37cd9d30857e52133296bfad1c976.
