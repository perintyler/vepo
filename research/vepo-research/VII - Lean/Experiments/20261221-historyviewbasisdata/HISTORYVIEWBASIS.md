# Calibrate probes for entire reply classes

```lean
import ViewBasisStrict
open Envelope Envelope.HistoryClassBasis Envelope.HistoryTripleSample
#check HistoryClassBasis.exactness
#check HistoryClassBasis.finite
#check HistoryClassBasis.calibrated
#check HistoryClassBasis.smaller
#check HistoryClassBasis.omitted
#check HistoryClassBasis.insufficient
#eval calibrate detailed probes HistoryCapture.coords
#eval calibrate HistoryCapture.singleton probes HistoryCapture.coords
```

A complete pool is a legal list of questions. For every legal question, choose a center and any outsider giving a different answer. A pool question must distinguish that outsider while keeping the center's whole answer class together. It may depend on the center, outsider and original question.

This is equivalent to representing the class of each center for every legal question list using questions from the pool. Keep all pool questions preserving the class. Every outsider disagrees on some original question and hence on a retained probe. Representing each center separately permits different lists for different centers. No claim about reproducing literal answers follows.

A pool exists even for an infinite question alphabet. One representative question per realizable single-question class suffices, at most two to the power of the number of inputs. This classical proof supplies no discovery procedure. Given a proved complete reference, a legal candidate pool and decidable replies, `calibrate` decides completeness by checking the reference questions. Without the reference proof the test only covers the supplied reference.

For the detailed reader the two coordinates recover the singleton classes of the omitted full reveal. Neither coordinate duplicates its partition. When the extra question singles out zero, the coordinates alone miss the three-input class. They still capture all two-input classes as defined in HISTORYVIEWTRIPLE.md.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryClassBasis.insufficient
python3.13 -B research/lean/historyviewbasis_controls.py
```
