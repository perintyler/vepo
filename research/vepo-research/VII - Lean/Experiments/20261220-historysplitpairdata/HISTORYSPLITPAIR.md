# Different questions in the same attempt

```lean
import DifferentLaw
open Envelope Envelope.HistoryDifferent Transcript
#check law
#check contrast
#eval (List.range 6).map HistoryDifferent.limit
#eval trace (fun p : Nat × Nat => (HistoryPairRead.bit 5 p.1, HistoryPairRead.bit 5 p.2))
  (HistoryDifferent.strategy 5 3 0 1 2)
```

Assume reliable Boolean replies and the same known old winner, oriented pair and ID order as in HISTORYPAIRED.md. Choose both chain lengths before seeing either reply. They can differ. Count one such pair as one attempt. The exact number of possible prices a deterministic equality test can handle in k attempts is

| k | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Common length | 1 | 2 | 4 | 8 | 16 | 32 |
| Separate lengths | 1 | 2 | 4 | 9 | 27 | 81 |

For k positive, take the larger of 2^k and 3^(k−1). Compare this capacity with C when the winner is known to be y and with 2C−1 (truncated at zero) for the uniform guarantee across all winners. In particular at C = 5 the latter needs three attempts with separate lengths and four with a common length.

## How the extra outcome helps

A threshold on each side partitions the possible equal prices into at most three intervals. The two price ranges remaining on a branch need not coincide. A final equality decision must rule out extra prices in either range. The lower bound tracks the size of their intersection. When the ranges differ, at most 3^(k−1) common prices fit for positive k. At zero attempts the intersection must be empty or the two ranges must be the same singleton.

For the construction keep an upper bound on the first price and a lower bound on the second. Test the first at one third and the second at two thirds. One outcome proves inequality. The other three reduce the overlap by a factor of three, exchanging sides in the middle. Reserve a final attempt to check the two outside boundaries. Queries beyond the price domain have a known answer, so the implementation submits legal lengths and ignores those bits. Small domains use bisection.

The history theorem includes the actual response hypothesis and excludes the cost of obtaining initial winners. Synthetic controls use recorded parent edges, an artificial subdivision, and independently evaluated raw winner IDs.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryDifferent.law
python3.13 -B research/lean/historysplitpair_controls.py
```
