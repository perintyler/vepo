# Conditional reads of saved Python targets

`reads.py` evaluates a tuple of decision trees. Each input is a stable Boolean observation at one full saved ID and one literal Python path. `Read(i, zero, one)` follows the corresponding branch for observation i. A Boolean leaf is the trial's flag. Branches may reuse a cached observation from another trial. No path may ask twice for the same observation.

Before execution, specify mutually independent input bits and an upper bound on each trial's probability of returning False. These are assumptions about the distribution of work that produced the targets. Different names, files and revisions do not establish independence. Do not use the probability bound if the assumptions do not hold conditional on all planning information. The result concerns the chance of no flags. It cannot replace a required check or quantify how likely a repository is to be clean after inspection.

## Example

Run with Python 3.13 in `research/foundations`.

```python
from fractions import Fraction
from reads import Read, certify, circle

trees = circle(3)
estimate = certify(3, trees, (Fraction(5, 8),) * 3)
assert estimate.load == 2
assert estimate.divisor == Fraction(21, 8)
assert Fraction(1, 2) <= estimate.miss < Fraction(5, 8)

# Ask the second question only when the first answer is False.
either = Read(0, Read(1, False, True), True)
assert certify(2, (either,), (Fraction(1, 4),)).miss == Fraction(1, 4)
```

`circle(n)` tests whether each marked root has another mark. Scan forward cyclically to the next mark or exhaustion. With three fair independent bits each trial misses with probability 5/8. All miss exactly when at most one bit is marked, with probability 1/2. Plugging the maximum of two simultaneous readers into the static fractional matching formula gives (5/8)^(3/2), below 1/2. That shortcut is unsafe even when the maximum holds on every execution.

For the Vepo adapter, start in the Slot root with `PYTHONPATH="$PWD/research/foundations"`. Setting the import path alone from an unrelated directory can leave the CLI unable to locate the repository. An invalid receipt aborts execution. No unread target is treated as clean.

For real targets call `run(sources, trees, misses)` with a tuple of distinct `Source(delta, path)` objects. The default adapter uses the named Vepo syntax response. True means a syntax fault on that target. A custom `inspect(delta, paths)` must return stable named Boolean labels. Execution recomputes the bound before any inspection. The result includes the bound, visited sources with answers in first-read order, and all trial flags. It may leave some inputs unread. Only the trial programs determine what runs.

## Certificates

Let D be relative entropy of any tilted joint input law Q against the independent reference and S the sum of the transcript relative entropies. A divisor c certifies S ≤ cD. Condition on all trials returning False to see that their joint probability is bounded by the product of the supplied marginal bounds raised to 1/c. The code rounds up to a multiple of 2^−48 by integer comparisons and also takes the smallest marginal bound.

* The static divisor counts the largest number of trees that can ever read the same input. This follows by [fixed-scope fractional matching](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf).
* For each input, group query paths into classes whose prior answers pairwise disagree somewhere. At most one member of each class can occur. The maximum class count over inputs bounds realized load. Greedy grouping can overestimate this load. At depth at most two the load suffices. For each destination, the maximum number of second reads from each distinct root can be attained simultaneously. Append dummy reads on skipping leaves to reach these maxima for every root answer. With constant total loads the entropy inequality follows by expanding residual divergence conditional on each leaf in a common order. At any prefix the number of unread copies per coordinate is constant. Pooling their conditional laws gives the original conditional law with that multiplicity, so convexity bounds the residual sum below by (tree count minus load) times D.
* For deeper trees the verifier tries two reveal strategies. The first reveals inputs in increasing index order. The second descends through the first True, then reveals the remaining inputs in increasing order. Assign a query to the first fitting strategy. On **every** completion consistent with its earlier answers those inputs must precede the query. The code checks every possible last mark for the second strategy. Each strategy pays the maximum class count among its assigned queries at a single input. These two costs add. An uncovered query disables this certificate. To prove the rule, expand the transcript divergences by query. At a fitting reveal step the query's prior answers define a union of reveal prefixes. Refining to these prefixes can only increase its average divergence by convexity. Each class then contributes at most once per step. The chain rule over the full reveal gives the claimed bound.
* For the exact circular scan shape in index order the verifier also uses 21/8. This applies to arbitrary Boolean labels at those leaves. A proof follows.

## Circle calculation

Let q be the product of Q's one-bit marginals, T the divergence of Q from q, B the sum of one-bit divergences from the original reference μ. Thus D=T+B. Write X=S−2D and X₀ for the same excess with reference q. First, X≤B. Roots cost B. Secondary queries before wrapping cost at most D by the forward reveal, since at most one reaches any given coordinate. Those after wrapping cost at most D by the second reveal, since only the last mark can wrap.

For each bit let u be the conditional probability under Q of any other mark given that bit. Write H(f) for the sum over coordinates of E[f ln f]−E[f]ln E[f] under their q marginals, using 0 ln 0 = 0. A secondary reader exists exactly when another mark exists. Pooling its possible histories by convexity gives H(u) ≤ 2T+X₀. Changing the product reference multiplies transcript likelihoods only on read bits, so X−X₀ is the sum of E[(1−u)ln(μᵢ/qᵢ)]. For a≥0 the supremum over μ of X−X₀−aB equals H(1+a−u), attained in the limit by normalizing (1+a−u)qᵢ separately at each coordinate. Taking a=1 and X≤B gives X₀≤−H(2−u).

For 0<a≤1 the ratio of second derivatives of the two generators for H(1+a−u)−H(2−u) and H(u)+H(2−u) is (1−a)u/[2(1+a−u)] ≤ (1−a)/(2a). Convexity gives the same inequality for the Jensen gaps, including endpoints by continuity. Thus X≤aB+(1−a)T/a. Taking a=(√5−1)/2 gives S≤((3+√5)/2)D < (21/8)D for D>0. Degenerate distributions follow by limits.

## Limits

The verifier supports 1 to 64 sources and 1 to 64 nonempty trees with at most 4096 expanded query nodes in total and at most one million ordered node pairs querying the same input, including self pairs. Use exact `Fraction` forecasts in [0,1] with denominator below 2^48. Source paths must be ordinary relative Python paths of at most 1024 characters. The checks certify conservative bounds. They do not find an optimal strategy or estimate forecast accuracy.
