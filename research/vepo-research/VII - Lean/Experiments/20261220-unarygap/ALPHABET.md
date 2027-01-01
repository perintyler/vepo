# How many different records does a file need?

In the model of [SUFFIX.md](SUFFIX.md), fix a list of free Boolean decisions and an integer cost function f depending only on those decisions. A realization has insertion/deletion distance equal to f plus one integer constant on every assignment. The target, menu and constant can depend on f. All alternatives are fixed words and each site reads only one bit. Indices may repeat. This is a file construction in the mathematical model. Native extraction or compilation may impose additional constraints.

All results below are in `CutModel.Alignment.Residual`.

| Records available | Exact test | Construction |
| --- | --- | --- |
| One | `Unary.complete` | The shifted function must be the absolute value of an integer affine form. `Unary.make` implements signed coefficients using nonnegative lengths. |
| Two or more | `Alternating.decision` | All mixed differences must be even. Use `Alternating.certified` to construct a file with two records. |
| Two, after doubling f | Every finitely supported integer function works | `Alternating.universal` gives both the file and the fixed offset. |

```lean
import UnaryGap
open CutModel CutModel.Alignment.Residual
#eval Unary.decideOne [0,1] (Unary.missing 2)
#eval Alternating.check [0,1] (Unary.missing 2)
#eval Alternating.check [0,1] Alternating.cross
#eval Unary.solve [0,1] (Unary.spike 3) 3
```

Expect false, true, false and [6]. The first two checks describe the same table with costs 2, 2, 2 and 0. `Unary.exampleFile` realizes it with two choices and target ab. A one-decision table always admits one record type up to a constant. The third check rejects the indicator of two-bit AND. In the last check the three low values are −3 and the high value is 3. Every one-letter realization needs offset 6.

## Why the tests work

For one letter only the difference of lengths matters. If |f| ≤ M then testing offsets from −M through 2M is sufficient. A larger offset can be reduced to M because signs must balance on every two-dimensional face. At each offset guess the signs at the all-off assignment and each one-bit change. These signed values determine the whole candidate affine form. Check its absolute value on all assignments.

For two letters parity is the only obstruction. The source length is affine and every common subsequence match saves two units. Subtract a constant and the selected unary terms to make the residual even. Encode half of it, shifted to be nonnegative, as numbers of failed clauses. For each clause, emit one optional a per satisfied literal, then a fixed b. Complementary optional copies of a after all separators keep the source length constant. Against (ab) repeated once per clause, exactly one extra match is earned for each satisfied clause. Append the selected unary terms to the trailing run.

These constructions can be large. The truth table expansion uses unary repetitions. The one-record solver scans a numerical offset range. Neither theorem guarantees a small file, low interaction width or compliance with native implementation limits. The supplied support hypothesis matters in both decision procedures.

Run the seven checks with `python3.13 -B research/lean/alphabet_controls.py` in the private Slot.

