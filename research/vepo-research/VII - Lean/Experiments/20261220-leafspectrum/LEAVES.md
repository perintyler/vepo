# Counting leaves in adaptive plans

A plan tests one Boolean decision at a time. Each leaf must leave a cost that is pairwise on the original bits and submodular after some flips. The quantities below are three independent minima for the same file. Competitors can use arbitrary natural-number decision indices.

| Symbol | What it measures |
| --- | --- |
| d | Minimum worst-case query depth |
| n | Fewest labels one can pin in advance to pass under every answer |
| k | Minimum number of leaves |
| m | Upper bound on distinct decision labels physically appearing in sites |

**LeafCount.spectrum** gives a complete test for whether such a file exists. It requires d ≤ n < k ≤ 2^d, plus m ≥ n+2 whenever n is positive. Zero queries give (0,0,1) with no labels required. The result is existential. It does not say every file admits one tree attaining all optima.

For example, depth two and two fixed pins allow either three or four leaves. At the same depth, three fixed pins force four leaves and require at least five labels. The file need only use two different letters in the construction with positive n.

## Run a small example

```lean
import LeafSpectrum
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.LeafCount
def arm : Plan := .ask 1 .leaf .leaf
def both : Plan := .ask 0 arm arm
def twice : Plan := .ask 1 arm .leaf
#eval [depth both, card (queries both), visits both]
#eval [depth (paint both 0 3), card (queries (paint both 0 3)), visits (paint both 0 3)]
#eval [leaves twice, visits twice]
#eval [depth (clip 1 both), visits (clip 1 both)]
```

The first two rows are [2,2,4] and [2,3,4]. Both trees have four leaves. The first reuses label 1 across separate branches. The second assigns distinct labels to all queries. These are tree statistics. The realization theorem builds costs having those optima. The third row [3,2] shows the difference between syntactic and reachable leaves. The last row [1,2] clips the first tree at one question.

## How the proof works

1. A repeated question on one path has a forced answer. `compress` removes such questions while preserving validity and using a subset of the labels. `Fresh` permits reuse in separate branches.
2. `countLaw` counts reachable leaves on any tree. For each assignment, raise two to the number of **distinct** questions it encounters. Average over the full cube of all queried labels. A leaf reached after r distinct questions receives a fraction 1/2^r of the assignments and contributes exactly one to the average. Lean uses an integer identity without division. Irrelevant labels cause no problem. A repeated entry in the ambient list repeats worlds with multiplicity.
3. `model` and `residualLaw` build a cost for any fresh plan on a declared list containing its labels and 0. A partial assignment passes exactly if at most two declared labels remain free or the pins contain the entire route selected by its answers. The formula uses the route of a completion. If the pins cover that route, all completions follow it.
4. Use a distinct declared list. Clip the tree once only two labels remain. `dominates` proves this minimizes distinct queries on **each** input. `smallest` then proves the leaf bound against all valid competitors. `jointLaw` also computes the depth and fixed optima.
5. `prescribe` chooses a binary tree with k leaves and depth d. `paint` uses precisely n labels by allowing the two child ranges to overlap. With n+2 declared labels, clipping never cuts a path short. `labelBound` forces all n+2 labels to occur for positive n.

See LABELS.md for the support and witness methods, REWARDS.md for disjoint groups, and [Samer and Szeider on backdoor trees](https://ac.tuwien.ac.at/files/pub/SamerSzeider08b.pdf) for the related SAT measure. These proofs concern the ordered alignment model. They do not bound the length of the smallest file or establish a Vepo implementation.

Run `python3.13 -B research/lean/leaf_controls.py` in the Slot. The five controls include independent optimization over finite tables. The larger examples check energy tables directly, without expanding the universal file encoding.
