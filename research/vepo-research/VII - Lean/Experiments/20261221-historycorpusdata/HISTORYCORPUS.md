# What can a finite workload certify?

```lean
import CorpusBoundary
open Cache Envelope
#eval Support.entries ([[(.ok 7,false),(.error (),false),(.ok 7,true)]] :
  List (List (Event Nat Unit)))
#check Support.law
#check Support.complete
#check Support.decoder
#check HistoryCorpus.accuracy
#check HistoryCorpus.exactCoverage
#check HistoryCorpus.law
```

The example returns [7,7]. Every successful acquisition counts, regardless of whether a hit was required. Errors retain their payload. The answer contract compares ordered event outputs for every query on each listed trace. It checks precisely the successfully acquired entries. For arbitrary Boolean answers and decoders the corpus certifies every entry exactly when every entry occurs successfully. A decoder can be chosen when answers agree within each observed code class and a total fallback function exists.

## Tagged histories

Use HISTORYFRONTIERTAGS.md. Ordinary tagged answers already decode. The additional question asks whether statuses match and the history substitutes for the reference under every legal continuation. The decoder compares the joint key with the reference key.

A corpus has a wrong answer exactly when it successfully acquires a hidden failure. This is a history with matching statuses that fails substitution yet passes all active tests. This statement needs no improvement assumption. When every matching-status failure on the observed list improves the reference, recognition there reduces to testing its minimal failures.

Under the same assumption on the full comparison list, acquiring every minimal failure suffices to make the two recognition verdicts agree. The exact condition is weaker. Whenever a minimal global failure passes all active tests, the corpus must contain **some** hidden failure. One such observation can certify the same negative verdict for every obstruction. It need not identify each one. No measurements here certify histories outside the supplied list.

Policy existence at each observation label is a separate check. If answers already fail, the implication between two joint policy contracts holds vacuously. Require accuracy explicitly for a positive certificate. See HISTORYCORPUSRECODE.md.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCorpus.exactCoverage
python3.13 -B research/lean/historycorpus_controls.py
```
