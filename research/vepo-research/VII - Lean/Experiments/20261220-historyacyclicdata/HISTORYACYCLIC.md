# One fresh vertex or two?

```lean
import CycleLaw
open Envelope Envelope.HistoryAcyclic
#check remaining
#check rowLaw
#check graphs
#check cuts
#check gap
#check zeroLaw
```

Test every ordered triple [x,x,y] with x and y distinct. Ask whether agreement guarantees agreement on every ordered pair [x,y]. Observe the ordered surviving IDs, raw winner ID and survivor winner ID. Absence counts as an observation. Only the source tests have a fresh vertex budget. The target permits zero or one parent per new vertex.

With room for at least two exposed IDs, the least budget is **two** on bounded unit rows when the source permits one parent. It is **one** on finite DAGs, even restricting comparisons to a single hidden edge deletion. The graph result permits any positive source parent allowance.

## Why the gap occurs

With one fresh vertex and unary source tests, the exact remaining condition for unary pair agreement is winner agreement on mutually reachable distinct exposed pairs. The source premise already gives off-diagonal reach agreement. If x cannot reach y, attach a child B to x. The triple [B,B,y] reduces to [B,y]. Every available pair score increases by one and no new candidate can win. If only the other direction is missing, exchange the roles. Acyclicity on the first side suffices to remove every mutual pair.

For the opposite direction, take exposed IDs 0 and 1. Both rows have zero self costs. Cost from 1 to 0 is three. Cost from 0 to 1 is three on the first side and two on the second. The pair changes winner from 0 to 1. The repeated triples always favor the repeated old input. With at most one fresh vertex, the survivors have no winner. With two children, one per old ID, the survivor winner exposes the difference.

The zero-budget lower bound on DAGs uses the general equivalence `zeroLaw`. A concrete deletion witness is in historyacyclic_raw_control.py. It also checks that attaching the child in the wrong direction can miss the change.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAcyclic.gap
python3.13 -B research/lean/historyacyclic_controls.py
```

The fixture control compares an acquired graph and a synthetic deletion. It checks ordering and score offsets on acquired labels. The universal claims concern the mathematical model.
