# Separate prices for worker capacity in each wave

Use the finite verification model of F176. Each local batch has an additive nonnegative integer vector of resource charges known when it is issued. A coordinate can count workers in a particular wave, another can count total requests. The one-task strategy set S is fixed and finite. Let c(x,s) be its charge vector on success. Define v(λ) as in F176 with discount 2^{−λ·c} and zero score on failure.

For a product of t copies and integer cap vector K, first test feasibility. For **every** input type with counts n_x, there must exist nonnegative integer counts n_{xs} on successful pairs satisfying

    Σ_s n_{xs}=n_x,    Σ_{xs} n_{xs} c(x,s) ≤ K.

This is necessary by taking one accepting transcript, restricting it to each task and hardwiring those actions on that path, rejecting off it. It suffices by giving each input vector separate advice identifying its successful strategy tuple. Infeasibility can persist at a fractional boundary. One mandatory probe of charge two per copy schedulable in either of two waves under caps (t,t) is possible for even t and impossible for odd t.

On all feasible sizes the exact leading rate is

    log₂ M_t(K) = t sup_{λ≥0} [ −λ·K/t − log₂ v(λ) ] + O(log(t+1)).

The constant is uniform over feasible K for the fixed task. The lower bound has no additive loss. It follows by the same product posterior and backward induction as F176 because the vector discount multiplies across tasks. The type-wise information upper bound also extends, using one Lagrange multiplier per resource. At a boundary take slightly relaxed resource limits then pass down by compactness. Substitution of the maximizing mixture at each multiplier gives the same upper bound even if maximizers in λ are only approached.

## Why exact saturation permits rounding

The remaining issue is replacing a fractional allocation on a type by integer counts without violating any cap. Rounding toward a single cheapest action need not respect several resources. Sol vector_rate gave the following argument, related to [fixed-matrix integer programming sensitivity](https://www.math.uwaterloo.ca/~bico/papers/sensitivity.pdf).

Add nonnegative integer slack variables so feasible counts satisfy Au=b' with fixed integral A. Take any nonnegative real feasible u and put f=floor(u). The integral residual r=A(u−f) ranges over a finite set. For each r consider all negative-part vectors of integer solutions z to Az=r. They have finitely many coordinatewise minimal elements by Dickson's lemma (an infinite sequence in a fixed nonnegative integer dimension has an infinite coordinatewise nondecreasing subsequence by successive coordinate extractions). Fix one solution per minimal vector. Any integer feasible v supplies z=v−f with negative part bounded by f. Hence a selected representative w has negative part bounded by f too. The vector f+w is integer feasible and its distance from u is bounded independently of the counts and caps. Applying this to information-minimizing allocations changes empirical information by O(log(t+1)/t). The conditional-type cover of F176 then applies. Check each batch's cost before dispatch even on a false message.

## Explicit worker frontier

Take t disjoint binary three-stage paths from F174. Each wave has at most K workers, one probe per worker. Put α=K/t. At α<3/2 it is impossible to verify all 3t entries. For 3/2≤α≤2 define

    l=α−1,    u=2−α,    β=2α−3,
    x=min(β, max(l/5, (β−u)/2)).

The advice rate in bits per path, up to O(log(t+1)/t), is

    1 − l H₂(x/l) − min(u, β−2x).

It vanishes for α≥2. The two internal breakpoints are 14/9 and 23/13. The initial region is limited by the number of wrong guesses, the middle by how many missing terminal inputs can be predicted, and the last by the opportunity to cover both possible terminal values. At α=5/3 this costs about 0.452 bits per path, compared with 0.345 for a pooled budget of 10t/3 requests.

To achieve the rate, in the first wave read every root and guess one middle address on lt paths. For j wrong guesses, the number of still missing middle answers is ut+j. The second wave can afford the actual entries plus βt−j extra terminal alternatives if j≤βt. Predict all remaining unknown terminal addresses and check their inputs. Uniform guesses for a fixed input give probability of acceptance

    2^{−t} Σ_{j≤βt} binom(lt,j) 2^{min(ut,βt−2j)}.

A family covering all inputs exists by the F174 union bound. The dominant term is at j/t close to x by entropy maximization on the two pieces. For α≥2 use only 2t workers per wave.

For necessity let w∈(0,1] be the second-wave discount, h=max(1/2,w) and z=2wh/(1+wh) the first-wave discount. Then z≤w. Under independent uniform tables the single-copy discounted success is at most z w² h. Here are the local cases.

* Earlier terminal queries can be charged in wave two since they can only give independent randomness for choosing necessary addresses. More formally condition on all terminal values and still require that the actual terminal entry be queried. Moving the charge later increases the discounted upper bound.
* With root first and no middle query, the optimum is z w² h. With root and one middle guess it is z² w(1+wh)/2, equal by choice of z. With root and both middle entries it is z³ w, no larger.
* With neither root nor middle early, the best coverage by independently selecting subsets of the two tables is w³ h², no larger as z≥wh. With one middle entry early but no root, omitting the other middle entry gives at most z w²/2 and including it at most z w³. Both middle entries early yield at most z² w².

Tensorization and the caps give a lower rate α log₂(zw)−log₂(z w² h), or

    l + β log₂ w − u log₂ h − l log₂(1+wh).

In the first region set w/(2+w)=β/l, taking a limit for β=0. In the middle set w=1/2. In the last set w²/(1+w²)=(β−u)/(2l). Direct substitution gives the claimed formula.

## Checks

Run python3.13 -B fixed.py. Enumerating all first probe subsets of one path, answer classes and all second choices confirmed the upper envelope for 20 rational discount pairs. The finite cover probability was compared with the entropy exponent at 18 settings through t=1872. This compares exponents, without claiming an exact minimum message count at each finite size. The initial run overflowed while displaying a large exact fraction. Its inputs and output remain, and the correction evaluates numerator and denominator logarithms separately. Charge ≤147404 structural units including allowance for the first pass. Inference costs unknown.

Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits. EVIDENCE.sha256 digest 8923ea18c189995199cacf1655005f5937877ed7817d4441170ef60f175c71dc.

Next investigate where repeated copies of a task can share a computation. What part of this duality survives a shared read?
