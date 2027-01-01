# Which ordinary operations suffice for cache numbering?

```lean
import CorpusQuestions
open Cache Envelope
#check QueryBasis.criterion
#check QueryBasis.grow
#check QueryBasis.basis
#check HistoryCorpus.existsList
#check HistoryCorpus.checked
```

Assume entries have equal keys exactly when all ordinary answers agree. Select a list of operations. On each demanded entry and successful acquisition, compare their answers to every selected operation. These bits must report equality correctly on those pairs. An empty list reports agreement.

Use the result with HISTORYCORPUSNUMBER.md. The numbering is faithful exactly when each unequal demand–acquisition pair differs on some selected operation. Two different undemanded keys can still have the same signature. This gives an explicit obligation when reusing a test list.

With k distinct full keys on acquired entries, some adequate list has length at most k−1, truncated at zero. If a required pair is still indistinguishable, add an operation separating it. This strictly increases the number of different answer lists and cannot exceed k. The existence result applies even to infinite query types. It supplies no search procedure for arbitrary queries.

For a tagged history panel, ordinary answers include refusal payloads. They characterize the joint code. The combined theorem keeps reference recognition separate. Assume the observed matching-status failures improve the reference, the selected operations suffice and equality bits are honest. Coverage of minimal observed failures together with a passing binary comparison of numbered keys is then equivalent to accurate corpus answers and directed transfer across all capacities. The ranked fixture illustrates that an adequate operation list can coexist with a failed recognition check.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCorpus.checked
python3.13 -B research/lean/historycorpusqueries_controls.py
```
