# Cover unbounded raw and reduced questions with finite lists

```lean
import ViewPrincipalGraph
open Envelope Envelope.HistoryPrincipal
#check HistoryPrincipal.rawComplete
#check HistoryPrincipal.reducedComplete
#check HistoryPrincipal.bridge
#check HistoryPrincipal.rawToReduced
#check HistoryPrincipal.reducedToRaw
#eval rawPool 2
#eval reducedPool 2
```

In the two-site shortcut family the input is a Boolean mask. For each legal word the raw ID comparison has the same equality classes as an antitone Boolean test. If an outsider has a different answer, test the set bits of the outsider when the center answers true. Test the unset bits when the center answers false. Agreement with the outsider on all those bits would contradict monotonicity. A single legal scan realizes that split. For the set bits use depth equal to their count. For the unset bits use depth one. Omit empty sides. These probes cover all centered classes, including those of arbitrarily long legal words with repetitions.

Reduced replies depend for equality only on which leaves occur together with the final site. One legal word per support suffices. Both lists also work at width zero.

Use the finite checker from HISTORYVIEWFINITE.md on the Boolean readers. The graph theorems equate its verdict with uniform adaptive validation over raw and reduced ID observations, in each direction. Only equality within a single legal question has to match across encodings. The semantic statement uses decidable equality of ID predicates, which may be classical. Executing the Boolean tests requires no comparison of predicates. This proves a model result, with the CLI supplying only ranks to a separate fixture.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPrincipal.reducedToRaw
python3.13 -B research/lean/historyviewprincipal_controls.py
```
