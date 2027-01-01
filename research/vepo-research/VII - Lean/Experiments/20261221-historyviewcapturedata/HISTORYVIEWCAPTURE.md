# Check whether a question list is sufficient

```lean
import ViewCaptureStrict
open Envelope Envelope.HistoryCapture Envelope.HistoryTripleSample
#check HistoryCapture.tests
#check HistoryCapture.law
#check HistoryCapture.calibration
#check HistoryCapture.captures
#check HistoryCapture.strict
#check HistoryTripleSample.basis
#eval HistoryCapture.compare HistoryCapture.singleton probes coords
#eval HistoryCapture.compare (extra true) probes coords
#eval HistoryCapture.compare (extra true) coords coords
```

Fix a reader with coordinate questions and decidable answers. Use a legal candidate probe list. For each pair of distinct inputs, allow hits on every input except those two. Construct the candidate's own identifying forward sample from HISTORYVIEWTRIPLE.md. Test it for validation against identity over all identifying adaptive strategies.

Passing these restricted tests is equivalent to the full inclusion criterion for every permission set, both directions and both identification settings. A missed pair with an outsider is exposed by withholding just that pair. When there is no outsider there is no missing third-input witness to check.

For a finite comparison use a reference list already known to capture all true two-element classes for the same reader. Check that each pair recognized by the reference is also recognized by the candidate. The final two evaluations show how using a deficient candidate as its own reference can give a false pass.

In the first evaluation the two coordinate questions suffice even though another legal question singles out zero. That question keeps 1 and 2 together and distinguishes zero, a split no coordinate supplies. This proves that representing every realizable triple split is strictly stronger than capturing the two-element classes, even with coordinate reads.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCapture.contrast
python3.13 -B research/lean/historyviewcapture_controls.py
```
