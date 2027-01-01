# Validate adaptive reply histories

```lean
import ViewAdaptiveApply
open Envelope Envelope.HistoryAdaptiveSample
#check HistoryAdaptiveSample.path
#check HistoryAdaptiveSample.sameRoute
#check HistoryAdaptiveSample.branchBound
#check HistoryAdaptiveSample.criterion
#check HistoryAdaptiveSample.jointChanges
#check HistoryAdaptiveSample.optimal
#eval examplePaths
#eval packedAdaptive 2 false true 12
```

A deterministic tree asks a word, sees its reply and either stops or asks the next question. Each realized path must be legal. The key is the ordered list of replies. Within a fixed tree equal keys imply equal question paths. The first Boolean in packedAdaptive is true for identity to transcript and false for transcript to identity. The second restricts the trees to those identifying every permitted input. The final bitset marks permitted packed masks.

Include all permitted inputs. If any input is permitted forward, or at least two are permitted in reverse, include both endpoints of every one-bit or incomparable pair. For identifying trees, skip pairs touching a permitted input. This is the least sample for raw and joint replies separately. The forward sample also characterizes changes between any two allowed trees using the same channel. With no identification constraint and an active threshold, the whole cube is needed.

To isolate a one-bit pair, ask every other coordinate. Stop on the chosen reply prefix and ask the last coordinate on any other prefix. This witness takes at most n questions. For the two-bit example, masks 0 and 1 stop after [3,5], while 2 and 3 receive [2,5] as well. Even joint replies now require inputs 0 and 1 with just 2 and 3 permitted. The static identifying case in HISTORYVIEWMENUS.md required only 2 and 3.

The minimum counts validation inputs for the shared sample. The bound on questions describes the one-bit witness. Incomparable pairs use separate fixed scripts.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAdaptiveSample.contrast
python3.13 -B research/lean/historyviewadaptive_controls.py
```
