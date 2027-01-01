# Optimizing caller retention with rewards

This experiment extends [caller retention](CALLER_RETENTION.md) on the same
two pinned Vepo revisions. From the repository root, run

```sh
python3.13 -B research/possibility/caller_rewards.py --keep 1431 --per-byte 1/3 --reward 1601=8000 --verify-formatter
```

The example requires caller 1431, rewards each retained caller byte by one
third of a labelled byte, and overrides the **total** reward for chunk 1601
with 8,000. Use zero-based chunk indices. The JSON lists the accepted
`domain`, the actually `retained` callers, the exact rational objective,
a fingerprint and a reversible attached ordinal. It also reports the
branch used and whether the selected map actually reaches the module.

For repeated queries import from this directory.

```python
from fractions import Fraction
from caller_rewards import Problem, Retention, Synthesis, materialize

seed = Retention(Problem())
engine = Synthesis(seed)
rewards = {j: Fraction(seed.problem.chunks[j][4], 3) for j in engine.domain}
value, loss, x, retained, conditioned, flow = engine.optimize(rewards, required=[1431])
summary = materialize(seed, x, verify_formatter=False)
```

The minimized objective is uniform mean labelled byte loss minus the sum of
the rewards of all retained callers in the domain. Mandatory callers must
be present even at zero reward. The API accepts nonnegative integers and
fractions. Missing rewards are zero. Unsupported indices are rejected.

## Why two branches

The module `crates/vepo-project/src/pnpm/build.rs` has six supported callers.
Retaining one requires its reach literal −2209. For example the cheapest
solution requiring caller 1431 alone can leave the module hidden. Adding
caller 1601 exposes a previously hidden switch and forces two providers.
Above the unrestricted minimum the mean increments are about 2,890.09 for
1431, 545.02 for 1601 and 6,895.83 together. This violates submodularity.
A single sum of nonnegative coverage charges cannot represent this response.

The compiler reconstructs one model over 416 inputs with no reach requirement
and one over 422 with that literal enforced. Each model has a verified
weighted coverage function for the minimum cost of retaining at least a
requested set. In the first model 176 charges have 241 incidences. In the
second 182 have 281. All 2^422 subsets are covered by the two models.
The compiler finds 503 newer donor callers under the syntactic policy.
The other 81 are outside the guarantee and may still appear in a result.
There is no claim of compiler acceptance, behavior, or dominance on other
revision pairs.

## Certificate construction

* Start with the checked 50-input certificate. Add one payment variable
  to each group of strict preference clauses. Its positive weight equals
  the cost of violating that preference. In the reachable branch, expand
  the eight-input block with six additional requests. Use one bit per
  assignment to propagate unit consequences in parallel. A clause forces
  a literal in lanes where every other literal is false.
* For each of the 16,384 local inputs, charge the forced payments and
  solve the residual hitting problems on uncovered conflicts. None of
  these mandatory payments intersects a component conditional on another
  block. The nine-switch correction in `reachable` is an instance-specific
  candidate hint. The verifier checks the actual clauses and cost. Equal
  outputs can share a check when the union of their inputs has that same
  output. This reduces the large block to 256 distinct witnesses.
* Propagate each potential outside request separately. Substitute any
  base requests it implies. On unowned switches apply the union of forced
  changes and charge the mandatory payments outside the reserved payer
  sets. The implied lower bound is additive, by disjointness.
* For every augmented clause, check whether **any** request combination
  could falsify it. In each affected base block collect choices that
  falsify the block's literals. Intersect the outside triggers permitted
  by those choices. Exclude triggers making originally false literals
  true. A violation exists if the remaining pool can flip every originally
  true literal. All those triggers can be selected together since any
  needed old activations can be supplied explicitly. The compiler rejects
  individually unsafe additions and checks all remaining ones jointly.
  This proves feasibility and attainment of the lower bound simultaneously.
* Invert the complementary local tables by the
  [coverage transform](https://arxiv.org/abs/1205.1587). Check nonnegativity
  and reconstruct every entry. Extend each charge to all requests
  triggering one of its original inputs and add the outside charges.
  Verify fingerprints of both domains and laws.

## Optimizing a query

Each request earns a reward and implies the payment of every incident
charge. A maximum closure cut chooses the requests and counts shared costs
once. Pin mandatory requests on the source side. Compare feasible branch
scores using the same baseline and integer scale. This uses the existing
exact cut implementation in `closure.py`. See also
[parametric maximum flow](https://www.cs.princeton.edu/techreports/1987/105.pdf).

Every candidate's actual caller set can be selected in at least one branch.
Conversely decoding a selected set can only increase reward since extra
retained labels have nonnegative rewards. Thus the best cut and the best
actual program have the same objective. The tool checks the winning image's
assignment, labels and exact score. With negative rewards that implication
would fail. The count of represented requests says nothing by itself about
the cost of rebuilding the two models.
