# Comparing prices on two histories

```lean
import PairedKey
open Envelope Envelope.HistoryPaired HistoryPairRead Transcript
#check run
#check capacity
#check law
#check key
#eval trace (both (bit 2) (bit 6)) (HistoryPaired.check 3 0 1 2)
#eval trace (both (bit 2) (bit 2)) (HistoryPaired.check 3 0 1 2)
```

Suppose both histories have the same known old winner c on sites x,y. Choose x distinct from c. Each attempt chooses one length for both histories, with the same ID order. Either it returns both truthful winner bits or the whole reply is marked missing. Up to e such joint erasures are allowed.

Follow the price search in HISTORYPAIRREAD.md until a mismatch. An unequal reply proves different prices. Agreement up to a leaf proves the same price. This costs exactly the worst-case attempt count in HISTORYPAIRRETRY.md for one price, counting a paired attempt as one. In the example above, the first trace is [6] and the second [6,5,4].

To see why an equality test can require this many attempts, consider one family realizing all prices 2 through 2C at the same three IDs. Equal pairs give at most two outcomes per successful attempt. If two distinct equal-price cases arrive at the same accepting leaf, a crossed unequal pair also arrives there. This remains true after a prefix of jointly missing replies. Separate omissions on the two sides require their own analysis.

## From prices to the full pair key

For bounded unit rows with common old ID bound, distance ceiling and valid reply tables, `key` says agreement under every legal continuation of [0,1] holds exactly when old reach agrees, all old pair winner IDs agree including absence, and all applicable paired price checks pass. The cost theorem concerns one price comparison. The key also needs reach and winner information over the interface.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPaired.key
python3.13 -B research/lean/historypaired_controls.py
```

The ranked graph comparison includes a synthetic subdivision of an edge. Acquisition is separate from chain simulation.
