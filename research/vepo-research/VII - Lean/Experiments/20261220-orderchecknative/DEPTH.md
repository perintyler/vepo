# Compute the exact adaptive trial budget

Use `Envelope.OrderedDepth.trials ids xs e` on the [ranked fork model](RANKED.md). It returns the least worst-case number of Boolean attempts needed to identify the world when up to e attempts can be erased and marked as such. It computes this number without enumerating questions or decision trees.

```lean
import OrderDepth
open Envelope.OrderedDepth
#eval counts [1,4] [0,2,3,5]
#eval counts [2,4] [0,1,3,5]
#eval trials [1,4] [0,2,3,5] 2
#eval trials [2,4] [0,1,3,5] 2
#eval trials [1,4] [5] 2
```

Here B is 5. The output gives groups [1,2,1] and [2,1,1], then budgets 5 and 4, then 0. Both populations have four possibilities. In the first, a pair in the middle cannot be split by comparing ranks, and either first comparison leaves three possibilities on one side. In the second, the first comparison can separate two pairs and the second question identifies the world. Two lost answers add two attempts in either case. With one candidate the answer is already known.

## Required inputs

* Each visible ID is below a common cut B. Include at least two distinct visible IDs. Duplicates in the visible list are harmless.
* Give each possible world a distinct label outside the visible set. For a label below B every visible vertex points to that one common terminal. B itself denotes an edgeless history. The candidate list may omit worlds or be in arbitrary order.
* Each successful request returns the correct stable old-target bit. Failed trials are marked and count against one global allowance. The code assumes these preconditions. Repeating a candidate can inflate the count.

## Calculation

1. Group labels by the greatest visible rank at or below them. Store zero for no such rank and one plus the visible rank otherwise. Sort groups by that key. Empty groups cost nothing.
2. A group of size s greater than zero needs s−1 singleton questions after all rank comparisons. Give the group width 2^(s−1). Starting at zero, round the current position up to the next multiple of this width, allowing equality, then add the width.
3. Round the logarithm base two of the final position up, using zero for positions 0 and 1. Add e when the resulting depth is positive.

For [1,2,1] the consecutive endpoints are 1,4,5. For [2,1,1] they are 2,3,4. Simply adding the widths yields 4 in both cases. Ordered alignment is essential.

## Proof map

| Declaration | Guarantee |
|---|---|
| normalLaw | Comparisons can precede all singleton questions without increasing worst-case depth. Individual paths may get longer. |
| arithmetic | Ordered binary placement is feasible exactly when the final endpoint fits the available power of two. |
| tagLaw and leafLaw | Equality of group keys is equality on all visible comparisons, and the residual group cost is exact. |
| necessity and sufficient | Splitting the ordered groups and branching on comparisons give equivalent budgets. |
| same and cost | The formula agrees with the recursive budget test. |
| optimal and forced | One fresh strategy suffices for all permitted policies. Even a policy-specific strategy needs the computed number of attempts. |

The grouping implementation scans and filters lists. It computes the budget, with no extracted request program or claimed wall-time improvement. The endpoint bound is 2^max(0,N−1) for N distinct candidates. The formula concerns this family of graph observations.

```sh
python3.13 -B research/lean/minimax_controls.py
python3.13 -B research/lean/library.py check Envelope.OrderedDepth.optimal
```

The first command runs a fresh audit and all five controls. The second is an independent way to replay the proof closure. The disposable fixture checks acquired rank order and modeled projections. It does not certify a native question interface.
