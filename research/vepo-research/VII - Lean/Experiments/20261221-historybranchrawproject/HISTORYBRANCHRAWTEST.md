# Recognizing a target with raw answers

```lean
import BranchRawOpt
open Envelope Envelope.HistoryBranchTest
#eval plan (fun i : Fin 3 => i.val != 1)
#check HistoryBranchTest.general
#check HistoryBranchTest.threshold
#check HistoryBranchTest.group
#check HistoryBranchTest.extreme
#check HistoryBranchTest.law
```

Use HISTORYBRANCHRAW.md's graph and raw winning ID, including absence. Test whether all n shortcuts match a known target.

| Target | Optimal questions |
| --- | ---: |
| No leaves | 0 |
| All shortcuts present or all absent at positive width | 1 |
| Both present and absent shortcuts | 2 |

For the expected missing shortcuts list the corresponding leaves once each and repeat the tip as many times as there are leaves in the list. The hub wins exactly if all those shortcuts are missing. For the expected present shortcuts list the leaves once each and include the tip just once. The root wins exactly if all those shortcuts are present. Skip empty groups. In the example the words are [2,4,6,6] and [3,6].

For a mixed target, every single question has the same answer on the target as on at least one constant pattern, by antitonicity. Without any questions a decision is possible only at width zero.

The theorem general applies to any fixed response function of the pattern and word. A deterministic terminating tree correct for every input must identify its target by the questions on the accepting path. Conversely, compare the replies to such a list with the target's replies, stopping at a mismatch. Thus the minimum worst-case and target costs agree. The construction uses classical equality of responses and assumes arbitrary supported words are available on every input.

Queries are charged per word. The approach may require many repeated symbols. Replacing the raw replies with reduced replies can hide a mismatch. The tests use synthetic edges and words on acquired ranks. They do not establish a Vepo query interface.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchTest.law
python3.13 -B research/lean/historybranchrawtest_controls.py
```
