# How many chain questions recover the price?

```lean
import PairReadLaw
open Envelope Envelope.HistoryPairRead Transcript
#check schedule
#check physical
#check recover
#check law
#check achieves
#eval depth 3
#eval readout (fun _ => false) (strategy 3 0 1 2)
#eval trace (fun _ => false) (strategy 3 0 1 2)
```

Use this after the old winning ID c for a pair is known. Handle absence directly. Choose the order x,y so c differs from x. Equal inputs have price zero under the unit conditions. Assume a common ID bound and a shortest-distance ceiling C on old rows. Each question starts from those rows and uses one new chain of the length requested. Its Boolean reply says whether c wins the raw comparison on x and the tip. See HISTORYPAIREXACT.md.

**The worst-case number of replies is the least b such that 2^b ≥ 2C − 1**, with zero at C = 0. The bound counts replies after learning the winner. Each individual chain uses at most 2C + 1 fresh sites. Neither cumulative chain length nor the cost of computing a reply is included.

The score lies in [1,C] for c = y and [2,2C] otherwise. To ask whether the score is at most j, use length j + 1 for c < x or j + 2 for c > x. Bisection stops at a singleton interval. With C = 3 and IDs x = 0, y = 1, c = 2, two false replies at lengths 6 and 7 give price 6. Some other prices take three replies.

The lower bound uses actual two-site rows with the same winning ID and each sum from 2 through 2C. It concerns trees with Boolean replies and no additional observations. Graph controls feed a table of separately computed replies to the executable strategy and check its trace.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPairRead.achieves
python3.13 -B research/lean/historypairread_controls.py
```
