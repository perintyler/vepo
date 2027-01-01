# How many distinct decisions are necessary?

See [adaptive pinning](ADAPTIVE.md) for the solver. Write d for minimum adaptive depth and n for minimum fixed size. For every feasible pair d ≤ n < 2^d the smallest possible number of distinct site labels is **n+2 if n is positive, zero otherwise**. Repeated labels count once, including those on fixed sites. Sparse numbering is allowed.

Any cost on at most two remaining bits fits a single table. Flipping one bit if needed makes that table submodular. Thus with m distinct labels, at most max(0,m−2) fixed pins are needed. A strict depth advantage needs d at least two, n at least three and m at least five.

## A smallest example by label count

```lean
import AdaptiveExampleLaw
open CutModel.Alignment.Residual CutModel.Alignment.Residual.Alternating
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap.Five
#eval (target cs.length).length
#eval (render (file cs []) (bits 0)).length
#eval depth plan
#eval (List.range 32).map (fun n => 12+amount (bits n))
```

The first three results are 8, 20 and 2. Number the bits a,b,c,d,e from zero. Ask a first. If it is false, ask b. If it is true, ask c. The energy is twelve plus twice the corresponding expression below.

| Branch | Expression using zero and one |
| --- | --- |
| a false | b d (1−e) |
| a true | c [b (1−d) + b (1−e) + d (1−e)] |

After those two queries each expression is a sum of submodular pair tables. For each possible fixed pair, some setting leaves a nonzero third difference among the other three bits. See `Five.sharp` and `Five.layout`. The result minimizes label count. String length and clause count remain open.

## General construction

Choose a binary tree with depth d and n internal nodes. Give every internal node its own label and add two extra labels. For every input, choose a queried bit and two other bits. A term confined to that path can have a nonzero third difference on this triple, yet remain submodular and pairwise at each leaf. Integer scaling combines the witnesses without cancelling earlier differences.

For the constructed costs, a partial assignment passes exactly when either at most two support labels are free or all queries on the selected route have been fixed. This criterion holds for each full assignment extending the pins. A fixed set must work on every route.

* `SupportGap.template` proves the criterion and both optima for globally distinct query labels.
* `SupportGap.spectrum` bounds semantic dependence by a support list.
* `SupportGap.minimumLabels` proves attainment and the lower bound on distinct site indices.

The general translation uses a truth table and can be large. The compact construction in ADAPTIVE.md has a separate length guarantee and uses more labels. The two general bounds have different witnesses.

Run `python3.13 -B research/lean/label_controls.py` in the private Slot. The disposable CLI test stores the target and all 32 rendered words on one guarded revision. It checks LF readback and recomputes insertion/deletion distances externally. No native branching implementation is assumed.
