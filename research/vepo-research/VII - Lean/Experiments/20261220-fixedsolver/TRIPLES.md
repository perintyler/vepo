# Finding a smallest fixed set after a cut failure

Use this when the choices to enumerate must be the same in every branch. See [PAIRWISE.md](PAIRWISE.md) for the leaf solver and [ADAPTIVE.md](ADAPTIVE.md) when different branches may query different bits.

```lean
import TripleRapid
open CutModel.Alignment.Residual CutModel.Alignment.Residual.Alternating
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap.Five
open CutModel.Alignment.Residual.PairwiseCost
#eval (Triples.edges (target cs.length) (file cs [])).length
#eval (Triples.rapid (target cs.length) (file cs []) [0,1,2,3,4]).map
  (fun (d,x) => (d.length,12+amount x))
```

Expect ten active triples and some (3,12). The cost uses the formula in [LABELS.md](LABELS.md). The returned list contains distinct indices allowed by the caller. The assignment minimizes the original file energy globally. Failure means that no fixed subset of the allowed labels works for the pairwise switched-cut solver.

## Two tests

1. Collect each increasing triple of site indices for which changing one bit changes the interaction between the other two somewhere. Eight synchronized rows keep the other choices identical across the eight corners. The fixed set must meet every such triple. This is necessary and sufficient for every residual cost to be pairwise.
2. For each joint assignment to a cover, compile the residual pairs. When considering additional pins, delete those same vertices from every signed graph. Every graph must admit a consistent flip assignment. Different graphs can use different flips. Combining signs from different backgrounds can create false conflicts.

The first stage branches on an uncovered triple and produces at most 3^k candidates at budget k. Every sufficient set of size at most k contains a candidate. A candidate may still need more pins. At the second stage, greedily extend a failing set while preserving failure. The remaining allowed indices form an inclusion-minimal set that every successful extension must meet. Branch on these indices. A seven-cycle control needs all seven alternatives in such a set. The first-stage bound does not apply here.

The eight-row bound counts distinct states after deduplication. With target length t and b distinct decisions shared across a boundary, at most 2^(8t+b) states remain there. The search can still be expensive. These are structural guarantees with no timing claim.

## Verification

* `coverLaw`, `exactPins` and `layered` justify the two tests.
* `budgetLaw`, `solveLaw` and `solveIff` prove budget feasibility, minimum pin count and assignment optimality.
* `rapidLaw` proves equality of the complete return value, including tie choices, when the row calculation replaces recursive alignment and redundant leaf tests are skipped.

Run `python3.13 -B research/lean/triple_controls.py` from the private Slot. This is a mathematical solver for ordered shared sites. The separate Vepo fixture in LABELS.md covers readback.
