# When does an added hit change recognition?

```lean
import ViewHitCases
open Envelope Envelope.HistoryHitRepair Cache
#check ViewHit.prior
#check ViewHit.priorHit
#check ViewHit.promoted
#check HistoryHitRepair.positive
#check HistoryHitRepair.fewer
#eval costs [coldT]
#eval costs [coldT,hotT]
#eval costs [oldT]
#eval costs [oldT,newT]
```

Keep the reset rule from HISTORYCOLDRESET.md. Any successful marked acquisition on an accepted addition has a key acquired somewhere in the original corpus. Its label has an old witness, and cold starts force the key to have been supplied on every path reaching that label. At positive depth a supported source includes the hit event in its preview, so the key occurs at an actual old hit.

This identifies a key. To infer that the concrete hit pattern was already hit, require the following condition. For each newly demanded input x, if any old demanded y has the same key as x, then x is itself among the old demands. Under positive-depth support this is necessary and sufficient for inclusion of demand sets. It allows collisions within those sets. Separating each demand from different acquired inputs suffices. Closure alone says nothing about policy feasibility.

For the fixed two-site history family, the same hit set lets us subtract new successful entries from the old missing patterns. This works for reduced, joint and raw modes. A sufficient acquisition budget remains sufficient, with no promise of strict savings. See HISTORYBRANCHBUDGETREPAIR.md.

At zero depth a cold acquisition of mask zero can become a hit on an added trace. At width one the three costs change from [0,0,0] to [1,1,1]. At positive depth a constant key can hide a change from mask zero to mask seven. In the width-three example the raw cost grows from three to six. Using the packed mask as key rejects that extension at depth one. These are costs in additional successful non-hit singletons. The examples model required hits and are independent of actual CLI cache behavior.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryHitRepair.collapse
python3.13 -B research/lean/historyviewhit_controls.py
```
