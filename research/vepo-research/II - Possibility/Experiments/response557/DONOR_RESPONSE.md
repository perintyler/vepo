# Navigate every nonnegative donor weight

Run in the [screened median](SCREENED_MEDIAN.md) environment.

```sh
python3.13 -B research/possibility/donor_response.py --side old --weight 3/10000
```

The program reports a selected image fingerprint and ordinal, and checks a round trip in the attached family. The default runs both donors at weight 1/10. Use exact integers or fractions. Even adjacent breakpoints can coincide after rounding.

```python
from fractions import Fraction
from donor_response import Problem, Response

p = Problem()
r = Response(p, "old")
k = r.locate(Fraction(3, 10000))
image, extension = r.select(r.starts[k])
restored = Response(p, "old", r.data)
assert restored.lines == r.lines
```

Use one reader and retain the side and problem mapping with the data. Each line stores the first weight, total uniform loss, donor distance and mismatch mask. Bisection takes logarithmically many exact comparisons. Materializing one image also needs propagation, reconstruction and validation. The flip stream requires the original problem and a pinned digest of all lines. It starts at the final donor, walks backwards and toggles a list of chunk indices per step. Each index takes two bytes with the top bit marking the last in its group. The changes determine both line coefficients. Intersect adjacent lines to recover the breakpoints.

## Objective

Give each of N distinct attached byte maps one vote. Minimize the uniform mean labelled byte distance plus λ times distance to the chosen donor, over screened candidates. Equivalently add Nλ donor votes. For a chunk of b bytes on which m voters agree with that donor, a mismatch changes the unnormalized cost by b(2m−N) + bt where t=Nλ. Relax all mismatch bits to independent choices, then learn forbidden patterns.

## How to certify an interval

For each proposed mask enforce every occurrence choice as a conjunction of signed reach and chunk guards or its negation. A propagation contradiction identifies a refuted partial pattern. Try deleting bits using incident clauses, then verify that pattern with a second propagator. Merge only blocks touched by the pattern. An inconclusive feasibility query with unresolved clauses stops the computation.

A block memoizes its minimum over the remaining half-line. Force unit patterns first. A bit with nonnegative cost can be cleared if every incident forbidden pattern requires it to be set. Clearing cannot make such a pattern hold, and its cost strictly increases to the right. Split disconnected components and sum at the union of their breakpoints. Otherwise branch on a frequent bit and take the lower hull of the resulting lines. Discarding parts behind the current position is sound because the sweep never retreats. The first retained line may extend left as a placeholder. Previously cached entries remain valid at all future positions.

The relaxation gives a lower bound. A feasible witness gives the same affine cost throughout its active interval. At an interior point, any other original minimizing line must agree identically or undercut on one side. For tied slope and intercept, union the two variation masks with the XOR of the witnesses. For independent components union variation masks on disjoint scopes. Hence zero variation proves uniqueness in the open interval. If a subsequent refinement continues the same line, every original mask on that line was already included at its first acceptance. Endpoints can tie. Select the right-hand winner there, including at zero.

## Pinned observations

| Direction | Unique open intervals | Learned patterns | Largest block | Memo states | Retained pieces charged | Flip bytes | Dense mask bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Old | 353 | 150 | 578 | 30771 | 110841 | 1190 | 85073 |
| New | 424 | 61 | 13 | 263 | 462 | 1836 | 102184 |

The old direction has 15 transitions where at least one chunk starts disagreeing with the donor while total distance falls. The first is interval 23 in zero-based numbering. The new direction has none. Dense storage counts one byte-aligned 1923-bit mask per interval. Neither encoding includes vote counts, source bytes, screen discovery, in-memory expanded lines or an independent proof. Compare construction work separately. The larger old block is substantially more expensive even though it produces fewer final intervals.

This combines [multiobjective discrete optimization](https://arxiv.org/abs/1802.08637) and conflict-directed refinement. Only supported cost lines are recovered. The number of patterns, branches and lines can grow exponentially. No execution, general source validity or timing claim follows from these results.
