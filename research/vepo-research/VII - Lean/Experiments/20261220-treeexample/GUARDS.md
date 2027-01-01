# When the shallowest tree needs more leaves

For a file in the ordered alignment model, a solver asks yes/no questions until the residual cost is pairwise and can be made submodular by flipping bits. A low depth bounds the number of sequential questions. A low leaf count bounds the number of terminal subproblems. The two objectives can conflict.

| Maximum depth | Minimum leaves on the witness |
| --- | --- |
| 0 through 3 | Infeasible |
| 4 | 12 |
| 5 or more | 11 |

`fileConflict` proves this table for one file with at most eleven distinct decision labels. Repeated questions, irrelevant labels and both leaf-count conventions are covered. The theorem gives an upper bound on the number of labels needed for a conflict. It leaves the minimum file size open.

## Inspect the finite certificate

```lean
import GuardExample
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.Guarded
#eval [depth fast, leaves fast, depth thin, leaves thin]
#eval [score truth 4 4294967295, score truth 5 4294967295]
#eval [check (List.range 5) table fast, check (List.range 5) table thin]
```

The three rows give [4,12,5,11], [12,11], [true,true]. The five-bit Boolean table has output at index x equal to bit x of 2010131199, with coordinate zero the least significant bit of x. These examples evaluate the table certificate. They do not materialize the eleven-label file.

* `GuardScore` represents the possible inputs by a 32-bit mask. A constant region costs one leaf. A mixed region at zero remaining depth costs a sentinel 33. Otherwise take the best sum over the five possible questions. The two numerical equalities use kernel reduction.
* `sound` in GuardLower proves a lower bound against arbitrary trees by tracking a set of labels that still vary. An irrelevant question can be skipped. The set shrinks after a relevant split, even if the remaining tree has unbounded depth. `upper` in GuardTable checks two explicit plans. `conflict` combines the bounds.

## Transfer a table to a file

`embed` in GuardEmbed accepts any integer-valued function supported on the first s input labels. Shift it to a nonnegative function f. Introduce s+1 new input labels, called guards. If u of these bits are true, the intermediate energy is −f(x)u². The binary file encoder doubles that energy and adds a constant.

1. When f is constant on a branch, the remaining energy is a submodular quadratic. If two guards remain free, the mixed difference in that pair recovers −4f(x) after encoding. For a pairwise cost that difference must be constant. Thus every valid leaf has either determined f or used at least s guard queries.
2. `simulate` keeps both children at an original input query. At another query, it keeps the child with fewer leaves. This saves a level and at least half the leaves. If f is unresolved at the end, the savings suffice to ask all s inputs. `liftPlan` proves the reverse implication.
3. `budgetLaw` and `reachLaw` preserve **joint** depth and leaf budgets. `fixedLaw` preserves the fixed size when all original inputs are allowed. Allowing only guards can change fixed-set feasibility.

The file may be large. This is a representation theorem for the model. It neither tests a Vepo solver nor asserts that leaf counts predict elapsed time. See LEAVES.md for separate minima, and [MurTree](https://arxiv.org/abs/2007.12652) for related depth and node constraints in classification.

Run `python3.13 -B research/lean/guard_controls.py` from the Slot for the six bounded checks.
