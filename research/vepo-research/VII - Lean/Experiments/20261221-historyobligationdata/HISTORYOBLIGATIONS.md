# Cache requirements with partial memory

```lean
import ObligationPanel
open Cache
#check Obligation.law
#check Obligation.criterion
#check Obligation.arbitrary
#check Obligation.blocked
```

Each observation label must specify one fixed resident set. Label the start of each allowed trace and each cut after an event. Add a transition between successive labels carrying the acquired key or error, and whether the event requires a hit. A false flag allows bypass. A true flag requires success with the key already resident. No transition may introduce an item except by acquiring it.

Seed the source of each required hit with its key. Whenever a target needs a key, propagate that requirement to the source unless the transition acquires the same key. Use the least closure, so an unseeded cycle alone requires nothing.

There is a policy exactly when all three checks pass.

1. No acquisition error demands a hit.
2. Every initial label has empty requirements.
3. Each label's forced keys fit simultaneously under the slot and byte budgets.

The least holdings are sufficient and contained in every valid policy. This applies to arbitrary observation graphs and arbitrary labeled trace collections. For a supplied graph, every edge is enforced even if unreachable from the specified starts.

## When forgetting breaks replay

Consider two traces. The first acquires A and then B, then requires a hit on A. The second acquires B twice and stops. Both are individually feasible in one slot. If the label after two events is the same on both traces, it must hold A. The second path never acquired A. Backward propagation reaches its empty start. No additional space fixes this. See ObligationForget.lean.

For the exact encoded prefix plus preview from HISTORYBELIEF.md, Obligation.arbitrary imposes no source feasibility assumption. With source feasibility the test agrees with the earlier union criterion. See HISTORYOBLIGATIONFINITE.md for the finite checker.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryObligation.law
python3.13 -B research/lean/historyobligations_controls.py
```
