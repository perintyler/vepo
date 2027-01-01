# Rewarding groups of decisions

Suppose the file earns two units off its distance for every listed group whose decisions all read true. Two ways to solve this file have very different costs. A solver that requires a pairwise residual on the original bits can face an arbitrary hitting-set problem. A solver that permits auxiliary bits can use a single cut immediately. This is a construction with known groups. It gives no general algorithm for recovering the groups from an unknown file.

## Work an example

Take groups {0,1,2} and {0,3,4}. Fixing label 0 works either way. False removes both terms. True leaves two pairs. No other single pin suffices on both branches. Splitting the shared label into two independent labels increases the minimum depth to two and the minimum leaf count to four.

```lean
import RewardVisits
open CutModel CutModel.Alignment.Residual.PairwiseCost.Triples
open CutModel.Alignment.Residual.PairwiseCost.Triples.Rewards
def shared : Graph := [[0,1,2],[0,3,4]]
def apart : Graph := [[0,1,2],[3,4,5]]
#eval (goal shared).length
#eval (network shared 0).length
#eval CutModel.value (Rewards.net shared) (fun _ => true) (fun _ => true)
#eval Rewards.weight apart
#eval Rewards.weight [[0,1,2,3,4,5]]
```

Expected values in order are 12 target letters, 8 arcs, cost 6, then 4 and 5 leaves for the two disjoint examples. The shared case violates the disjointness hypothesis of the product formula.

## Use the results

* `Rewards.transfer` in RewardFile realizes the cost in one two-letter alignment. For a group of length r, charge only the first false occurrence. Its position contributes one unsatisfied clause. The other clauses pass. Add the fixed offset from all clauses. `sizes` gives target length 2r and rendered length r + r(r+1)/2 per group.
* `fileLaw` tests any restrictions. Discard groups with a pinned false coordinate, then drop pinned true coordinates. Every remaining group must have at most two distinct labels. Overlapping groups cannot cancel the negative third difference at all ones.
* `sameBudget` and `attain` compute the worst case via the all-true path. Fixing a common set must leave at most two distinct labels per group. With three distinct labels in each group, `reduction` says to hit each group once. If answers can be chosen, `chooseValues` only requires hitting groups with more than two distinct labels, even for large groups.
* `represented` puts a fresh auxiliary between the true terminal and each group's members. All capacities are two. Set the auxiliary to the conjunction to attain the minimum. `arcCount` counts one arc per group plus one per occurrence. Empty groups and repeats work.
* `leafBudget` assumes no repeated label anywhere in the flattened list. Provided the permitted labels suffice, multiply max(1,r−1) over groups. A group of six requires four queries in the worst case. A fixed four-label split explores 16 answers. Stopping at the first false answer uses only five leaves. Repeated queries are charged only for consistent answer paths by `reachableLeaves`.

These results concern the ordered-site alignment model. They do not identify a native Vepo optimization. See TRIPLES.md for arbitrary files and ADAPTIVE.md for the definitions. The auxiliary identity is classical, see [Freedman and Drineas, §2.4](https://legacy-sites.tlt.harvard.edu/~cs278/papers/freedman.pdf#page=5). The combination with the one-file construction permits a direct comparison of both solvers on the same input.

Run `python3.13 -B research/lean/reward_controls.py` from the Slot for a fresh dependency build and the five finite checks.
