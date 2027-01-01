# Recovering the old winner without asking for it

```lean
import UnknownRead
open Envelope Envelope.HistoryUnknown
#check chainLaw
#check key
#check law
#check inferLaw
#check noneLaw
#eval HistoryUnknown.infer 1 0 1 (fun k => if k<4 then 0 else 2)
  (fun k => if k<4 then 1 else 2)
#eval HistoryUnknown.infer 1 0 1 (fun _ => 0) (fun _ => 1)
```

For two distinct old sites x,y make a fresh tip B with an edge to y and a private chain of length L to x. Read the raw winning ID on [x,B]. Repeat with the roles reversed. Assume a fresh legal extension per probe and a shortest-distance ceiling C on bounded unit rows.

The chain route gives candidate x at price L. The other route gives the old winner c at its old price plus one if any common ancestor exists. Thus the first length showing c distinct from x is the old price plus one when c precedes x, plus two otherwise. At any fixed maximum length, `chainLaw` characterizes exactly the part of the old optimum visible to this oriented sweep.

The executable `infer` receives valid raw ID tables for both orientations through length 2C+2. Try the longest chain. If its winner is the starting site, try the other orientation. A different ID licenses the bisection of HISTORYPAIRREAD.md. The result is an optional (price, ID). The examples above return some (2,2) and none. The table contract still uses two lengths at C = 0.

## Sharpness and scope

For histories with common ID bound and unit rows, `key` characterizes agreement on all continuations of the distinct pair pattern by visible reachability and equal raw sweeps. It suffices that each old optimum for distinct sites can be seen in at least one orientation on its own history. A numerical distance ceiling is optional with this coverage promise.

Under a common ceiling C, `law` proves a sharp uniform maximum length of 2C+2 when C is positive. Two exposed sites with no common ancestor cannot be distinguished by shorter sweeps from two sites at distance C from a common hidden ancestor ordered after both. Reachability on the exposed sites also agrees. At C = 0 reachability alone suffices. This concerns only the indicated raw sweeps. The richer observations in HISTORYPAIREXACT.md include the original old pair and have a different bound.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryUnknown.inferLaw
python3.13 -B research/lean/historyunknown_controls.py
```

Controls evaluate Lean chains over small graphs and acquired ranks with synthetic edge changes. Table acquisition and native history conformance remain separate obligations.
