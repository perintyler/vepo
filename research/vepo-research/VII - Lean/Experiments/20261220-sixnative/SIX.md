# Six labels are necessary and sufficient

An ordered file can force a choice between minimizing worst-case questions and minimizing the number of leaves. The smallest number of distinct decision labels for this conflict is **six**. `conflictSize` in SmallMinimum proves both directions. This counts distinct site labels even if some indices are sparse.

## The witness

The file uses 17 clauses and 44 literal occurrences. It has an alternating two-letter target of length 34. Every assignment renders 61 records. The distance on assignment x is 35 plus twice the entry of `six` indexed by x. Coordinate zero is the low bit. The 64 entries are packed in groups of three bits, starting at the low end of `code`, with four added to every entry.

| Constraint | Result |
| --- | --- |
| At most two questions | Infeasible |
| At most three questions | Six leaves suffice and five fail |
| At least four questions available | Five leaves suffice and four fail |

Both structural and reachable leaf budgets give this table. A leaf must admit a sum of pairwise costs and a consistent choice of bit flips making the residual submodular. The solver may ask irrelevant or repeated questions. It may choose flips separately at each leaf.

```lean
import SmallMinimum
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SmallConflict
#eval [sampleClauses.length,goalSix.length,(labels fileSix).length]
#eval [depth shallow,leaves shallow,depth spine,leaves spine]
#eval kids [0,1,2,3,4,5] six (test 2)
#eval test 3 [0,1,2,3,4,5] six
```

Expect [17,34,6], [3,6,4,5], [36,66,66,6,6,34] and 6. The third row gives the sums of lower certificates under the six possible first questions. Large numbers can include an infeasibility sentinel of 33. They are not exact leaf counts.

## Why fewer labels cannot work

After at most m−2 relevant questions only two labels remain, for any m ≥ 2. `shorten` can enforce this cap on every valid tree without increasing its leaf count. If a depth budget d and a leaf budget k each work separately and fail together, the shallow tree forces k < 2^d. Every k-leaf tree has depth at most k−1, so k ≥ d+2. Consequently d ≥ 3. The shortened small tree forces d < m−2. Thus m ≥ 6.

For the witness, `probe` uses necessary conditions on a three-bit face. It checks a mixed difference and the signs around a triangle. `lowerScore` propagates these lower certificates. `verified` separately checks sufficient conditions for the explicit upper trees. `twiceBudget` transports the tradeoff through the file encoder. See GUARDS.md for the general table transfer.

## Reproduce

Run `python3.13 -B research/lean/six_controls.py` in the Slot. The independent tests include two candidate tables, all proper restrictions of the witness, the six first questions, prefix alignment on all 64 assignments and a disposable Vepo fork. The fork stores 65 LF-delimited files. Readback checks the path, content and full revision before recomputing distances. Removing the last target record changes every distance.

This tests LF persistence and the mathematical file model. The results establish neither a native solver nor minimum target length, source length or clause count.
