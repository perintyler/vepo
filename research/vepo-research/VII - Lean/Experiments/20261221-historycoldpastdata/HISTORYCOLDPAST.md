# When can the cache guard be skipped?

```lean
import PastViewRepair
open Cache Envelope
#check PastView.common
#check PastView.safe
#check PastView.law
#check PastView.preview
#check PastView.compare
#check PastView.strict
#check HistoryPastRepair.previewLaw
#check HistoryPastRepair.compact
#eval Compile.preview SingletonTrace.source id 0 SingletonTrace.enough
#eval Compile.preview (SingletonTrace.augmented SingletonTrace.source [.error ()]) id 0 SingletonTrace.enough
```

Fix the observation function. For each observed label, intersect the sets of successfully supplied keys over all prefixes that reach it. At an unobserved label use the empty set. If starts can be empty, every forced key lies in this intersection. Follow the forcing condition backward to the step that supplied it. Reaching a start without such a step would violate the empty-start condition.

For each added non-hit singleton, check that the intersection at its start is empty and at its end contains only a key it supplies. On error the latter must also be empty. This suffices to preserve the full set of feasible capacities. It can reject valid additions when supplied keys are optional. PastView.strict proves this for an old singleton at 0, a new singleton at 1, and the elapsed-length label. HISTORYCOLDGUARD.md gives the exact check.

When equal labels determine the same set of previously supplied keys, both intersection conditions follow automatically. Remembering the entire encoded history suffices at every lookahead depth. Keeping only the supplied set also gives this guarantee, without implying that it admits all the same policies as the full history.

Applying this to the repair test in HISTORYCOLDREPAIR.md gives a simpler decision. Check recognition within budget and check policy feasibility on the original corpus. The old feasible capacities transfer unchanged, even with key aliases. No claim about the decoding of aliased keys is needed.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPastRepair.previewLaw
python3.13 -B research/lean/historycoldpast_controls.py
```
