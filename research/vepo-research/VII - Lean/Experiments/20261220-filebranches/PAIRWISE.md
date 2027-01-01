# From a long file to an exact optimizer

Use the file model and equality conventions in [SUFFIX.md](SUFFIX.md). The input is one target and an ordered list of sites. Each site reads one Boolean decision and emits a word. Equal indices select the same bit. The optimizer assumes every assignment to these indices is legal.

The procedures in `CutModel.Alignment.Residual.PairwiseCost` make different promises. A failed procedure need not preclude success by another.

| Procedure | What success means | What failure establishes |
| --- | --- | --- |
| `exactTest t ss` | `generated t ss` gives pairwise tables with the exact energy on every assignment | No finite sum of two-decision tables gives this energy on the original bits |
| `findFlip t ss` | A coordinate flip makes the energy submodular | No switched cut, even allowing auxiliary variables |
| `network t ss` | A flip and a network reproduce the pairwise cost | Either the cost is not pairwise or it admits no switched cut |
| `search t ss D` | The file is pairwise and pinning D suffices for the earlier switched cut solver | The original test or a residual switch failed |
| `solveFile t ss D` | After fixing D, every residual is pairwise and admits a switched cut | At least one residual fails one of those two tests |

Both search procedures return a global minimum when they succeed. D names decisions to branch on. The solver tries all their values. It can choose different flips across branches. Pinning every index makes all costs constant inside their branches, at the expense of enumerating assignments. Deduplicate D before enumerating to avoid repeated branches.

## Two controls that separate the tests

```lean
import PairwiseBranches
open CutModel.Alignment.Residual CutModel.Alignment.Residual.PairwiseCost
#eval exactTest goal cubic
#eval (findFlip goal cubic).isSome
#eval (network goal cubic).isSome
#eval (solveFile [Alternating.a,Alternating.b] switchSites [2]).map crossing
```

Expect false, true, false and some 3. The cubic example costs two when all three bits are on and four elsewhere. Its mixed differences vary, so no pairwise table list fits. The theorem `beyond` gives an explicit cut with a single auxiliary bit. In the last example the two settings of bit 2 demand opposite flip parities on the surviving pair. Each branch works independently. A requirement for one common flip would reject it.

## Proof map

* `representation`, `testLaw` and `compiled` characterize pairwise tables by constant mixed differences. Only the baseline, first differences and pair coefficients are needed after recognition.
* `colorsLaw` and `rangeLaw` treat all background assignments. Every positive difference requires different flip bits. Every negative one requires equal bits. `obstruction` is necessary for switched cuts. Submodularity alone provides no general cut construction here.
* `fixedLaw` and `commonLaw` retain all signs on surviving pairs when one common flip is required. These include signs from different pin assignments.
* `bestPins` establishes existence of a smallest deletion set for a pairwise input. `solveFileLaw` and `solveFileBest` work on arbitrary inputs for a supplied fixed set. They make no optimality claim about that set.

Run `python3.13 -B research/lean/pairwise_controls.py` from the private Slot. The tests compare the mathematical procedures with independent finite enumerations. No timing or native Rust optimization claim follows.

