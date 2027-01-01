# Optimize with a hard cap on donor distance

Use the [screened median](SCREENED_MEDIAN.md) environment from the Slot root. This builds the [donor response](DONOR_RESPONSE.md) and solves all 66598 integer budgets from 2093476 through 2160073 bytes to the newer donor. Each solution minimizes the mean labelled distance to the original uniform population subject to the cap. Every optimal map counts once. The default budget chooses the best exactly balanced map.

```sh
python3.13 -B research/possibility/donor_budget.py --verify-formatter
```

Use `--limit 2126774` to request another budget. The output includes a selected image fingerprint, its original attached ordinal, the number of optimizers and charged operation counts. For repeated queries keep one index in a single reader.

```python
from donor_budget import Budgets, Problem, Response

problem = Problem()
index = Budgets(Response(problem, "new"))
total_loss, count, distance = index.lookup(2094296)
files, full = index.select(2094296)
assert count == 1 and distance == 2094296
assert problem.a.select(problem.a.rank(files)) == (files, full)
```

## Why a hard cap changes the answer

At the 81st positive new-donor breakpoint, the optimal distance drops by 66597. Linear pricing skips the interior of that jump. The budget index finds 43995 distinct optimal scores, including 43993 improvements inside the jump. Across 23150 budgets the selected map has company, with up to nine optimizers. Lookup takes logarithmically many comparisons. Selection also reconstructs a full witness and validates the original rules and scores.

All 201 chunks common to both donors are compulsory in the original family. Unit propagation and refuting the negation of the remaining required literal check this from the base constraints. Distances to the two donors therefore sum to 4188592. Both positive donor weights together can only select according to their difference. Perfect balance is attainable at half that sum. At this budget the best map uses the full allowance and uniquely minimizes mean loss among perfectly balanced maps. The two labelled byte distances depend on the stream alignment. The program makes no behavioral or build claim.

## One bound for the whole interval

Write U for total distance to all N voters and d for distance to the new donor. Let the crossing weight be p/q, its nearer solution have loss U₀ and distance d₀, and P=Np. For changes from that solution define h=d−d₀ and the integer excess c=q(U−U₀)+Ph. Global optimality at the crossing implies c≥0.

For any verified feasible upper bound M(B) on U under d≤B, every optimizer has c≤q(M(B)−U₀)+P(B−d₀). Take the maximum of these bounds across the budget range. Improve M by using known priced witnesses with the algebra.rs switch 886 in either position. Check that only two unconditional chunks change and the single residual implication is satisfied by an active occurrence requiring 2109. The switched witnesses only need to be feasible. This use of [Lagrangian relaxation](https://www.anderson.ucla.edu/faculty_pages/art.geoffrion/home/docs/Ch%209%20from%2050%20Years%20of%20Integer%20Programming.pdf) tightens the excess cap without solving any individual budget.

A changed occurrence can have *negative* excess. Reuse the verified preference conflicts at the crossing. Split the conflict graph by shared occurrence, and check every local pattern that hits all its groups. Each component has nonnegative minimum. Check the same for uncovered labels. Thus a label unable to change locally within the cap is fixed globally in all relevant solutions. Force those choices on the original clauses and propagate.

## Exact resource tables

Join remaining variables by both clause and occurrence scopes. Each resulting independent block can replace itself in the reference solution, so each option in a complete block has nonnegative excess. The largest block has 88 variables. Within a block, recursively condition on a high-degree variable, charge newly determined terms once, and separate components again. Pass a running table through the components, starting each alternative branch from the same input. For each exact h keep minimum c and count. Ties add across disjoint choices. Counts multiply across independent products. A more expensive completion at identical h cannot help. Temporary subproblems can have negative costs and distances, so preserve the full range inside a block.

## Count ties with a smaller frontier

At block boundaries compare original loss changes c−Ph. A no-heavier, strictly cheaper replacement would contradict optimality for any completion. For equal loss, keep just the lightest position and its multiplicity together with a margin bounding the additional distance to a heavier tied alternative. Dropping a heavier tie reduces that margin to at most the distance between the positions. When combining independent choices, take the minimum of their margins because additional tied distances are nonnegative. Merging identical positions adds multiplicities and takes the minimum margin.

Every omitted winner would have to reduce to a retained position through equal-score replacements alone. It would consume at least the propagated margin. Certify the count only when the budget slack is strictly smaller. For a single choice between equally good distances zero and one the shortcut must abstain at budget one. A complete tie-preserving [multiobjective](https://arxiv.org/abs/1802.08637) comparison provides the reference score and count digests on this pair. All budgets pass, with at least two bytes of clearance.

The construction can still grow exponentially with component width and pseudo-polynomially with byte range. The pinned calculation stops on resource limits, unresolved constraints, unsupported mappings or failed certificates. Parser and formatter validation has the same limitations as in the screened median.
