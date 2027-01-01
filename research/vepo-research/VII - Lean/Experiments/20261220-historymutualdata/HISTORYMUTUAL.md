# A rejection test for unary probes

```lean
import MutualCheck
open Envelope Envelope.HistoryMutual
#eval candidate 1 [0,0,1] [0,1]
#eval candidate 2 [0,0,1] [0,1]
#eval candidate 1 [0,0,1,2] [0,1]
#check candidateLaw
#check necessary
#check reject
```

Both sides allow one parent per fresh vertex. The source has budget d for fresh vertices. For a mixed target projection w fitting the exposed cap, test each source pattern u as follows.

1. Count distinct IDs. The source must fit into d fresh IDs plus the number of distinct old IDs in w.
2. Either the nonempty raw source can be relabeled to have proportional counts to w, or some nonempty proportional representative of w has length at most both d and the number of distinct source symbols.

The examples return false, true, true. In the last example the final two symbols map to the same old ID. One fresh ID suffices to permit the injective naming. A false result for every source certifies failure given the target projection. This module proves necessity. A positive result on one projection leaves all the others to check.

## Why filtering costs fresh IDs

The witness adds expensive reach from every exposed site to every other site. A hidden candidate wins at exactly the selected proportions, where it wins a tie on ID. Removing it leaves the optimum unchanged off those proportions. For the filtered list to have an old-entry projection of length at least two, every surviving ID must be fresh. Any other survivor can reach an exposed survivor through its entry, which would have removed that exposed ID. Each survivor contributes once after deduplication, even if repeated in the input. Several survivors can still share an old entry.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryMutual.reject
python3.13 -B research/lean/historymutual_controls.py
```

The rows are abstract and deliberately permit mutual reach. The DAG thresholds in HISTORYACYCLIC.md show why this matters. The fixture supplies ranked IDs for testing the calculation.
