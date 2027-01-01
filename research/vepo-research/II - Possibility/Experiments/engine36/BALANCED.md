# Addressable edit families with a guaranteed score

Use `balanced` when every varying edit should be offered equally often, edits can move together and every selected mask must reach a signed score threshold. This opt-in research code takes a constraint model, just like [independent menus](MENUS.md) and [their score frontiers](FLOORS.md).

From the repository root with Python 3.13

```sh
PYTHONPATH=research/possibility python3.13 -B - <<'PY'
from balanced import balanced

menu = balanced([1, -1, 0], [(-1, 2)], minimum=0)
assert menu.count == 4
assert set(menu.controls) == {0b011, 0b100}
for j in range(menu.count):
    mask = menu.decode(j)
    assert menu.encode(mask) == j
    print(j, format(mask, "03b"))
PY
```

The low bit controls edit 1, which requires edit 2. The first two edits must move together to keep a nonnegative score. The third can move independently. The example enumerates only four masks. For a large family call `decode(j)` directly at any integer address from zero through `count - 1`.

## Contract

* Gains are signed integers with at most 64 magnitude bits. A chosen edit adds its gain. Clauses use signed one-based literals. Supported constraints are implications and mixed ternaries already implied by binary reachability. Set bits in keyword `off` to force edits absent.
* The result maximizes the number of distinct masks among nonempty uniform families with each bit either fixed or on exactly half the time. Return `None` when infeasible. Invalid models raise `ValueError`. A work limit raises `OverflowError` and leaves the answer unknown.
* `low` and `high` are intersections and unions. Neither need be selectable at the given threshold. Each member toggles whole disjoint masks from `controls`. Some combinations fail the threshold or would leave the complementary member below it. `encode` rejects all outsiders with `ValueError`. Bad addresses raise `IndexError`.
* The algorithm counts masks. Distinct bytes require an additional injectivity argument, such as comparing `count_snapshots` over the entire enclosing raw hunk interval to its size. Parser labels, compilation, availability and utility depend on separate evidence. No implicit file reads or writes.
* Complement on every varying bit reverses the rank. For b=floor(log₂ count)≥1, the first and last 2^(b−1) ranks give a balanced subset addressable by exactly b bits. Taking the first 2^b ranks alone can bias individual switches.

## Correctness outline

For a fair set, label each implication vertex 0, varying, or 1. The labels are monotone. Comparable varying bits agree everywhere by equal means and pointwise order. Contract strongly connected components, remove exclusions with all implication predecessors, and reduce transitive edges. Paths between varying edits consist entirely of varying edits. Connected components of the induced varying cover graph therefore give all mandatory equalities. Every combination of these controls satisfies the implications.

Fix such a labeling. Every balanced subset has the same mean M, the fixed gain plus half the sum of varying gains. With floor G, no set exists if M is below G. Otherwise keep exactly the masks with scores in [G,2M−G]. Complement closure guarantees balance when nonempty. Any threshold-legal additions have centered scores strictly above M−G, while removals have centered scores at most M−G. Balancing a nonzero addition requires strictly more removals, making this band uniquely largest for the labeling.

A min-fill elimination pass stores the best doubled mean by boundary labels, connectivity partition and count of finished controls. The second pass keeps signed weights on unfinished blocks, maximum fixed and finished score, and a sorted vector of nonnegative losses for toggling finished controls away from preferred settings. Joins merge intersecting blocks and add the gains charged in disjoint processed sets. The last forgotten vertex closes a block. With equal labels, partition and finished count, pair the sorted losses and match open orientations. Discard a profile when the other profile's baseline advantage covers every adverse loss difference and open-gain difference simultaneously. The pairing preserves complements even if later paths merge open blocks.

A certified incumbent of N selections forces any improvement to have at least K=N.bit_length() controls. For any nonnegative integer price p, global potential 2M+p·dimension has upper bound U from the first pass. With equal boundary labels and partition, a partial record trailing another by more than U−2G−pK cannot improve. Replacing it would preserve all future joins and exceed U. When K equals maximum dimension only keep maximum finished count per boundary. Isolated SCCs need only the prefix of smallest absolute weights for each free count, with every other one fixed favorably.

The subset-sum polynomial counts orientations by loss. Its mirrored coefficients permit half-table construction by logarithmic differentiation. A binary merge tree indexes first by total loss, then left loss and the two subranks. Complement reverses every order, including tied zero-weight leaves. See also [Cover on enumerative source encoding](https://isl.stanford.edu/~cover/papers/transIT/0073cove.pdf) and [cost-based domain filtering](https://www.dcs.gla.ac.uk/~pat/cpM/jchoco/knapsack/papers/focacci99.pdf).

## Limits

The code guards 2,000 edits, 10,000 clauses and bags of at most 15 vertices. Each pass bounds bag assignments, products, table insertions and comparisons. The frontier can grow exponentially even on forests. For example, two predecessors and two successors share one center, with gains (−1,−1), −1 and (2,2). Maximum dimension requires the center fixed, choosing between scores (0,2,2,4) and (1,2,2,3). Disjoint copies scaled by distinct powers of two have equal means and different maxima at full dimension, giving exponentially many incomparable distributions.

Polynomial work depends on numeric magnitudes. Degree is capped at 100,000, the index at 100,000 stored coefficients and two million recurrence slots, and a query at one million split and sum visits. The index can hit its own limit after optimization. These are bounded research tools for trusted inputs. The guards do not measure elapsed time or total memory. Run tests with `python3.13 -B -m unittest discover -s research/possibility -v`.
