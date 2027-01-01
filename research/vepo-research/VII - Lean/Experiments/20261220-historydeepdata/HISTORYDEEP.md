# Every input word can still miss a binary distinction

```lean
import DeepTransfer
open Envelope Envelope.HistoryDeep
#check all
#check hidden
#check changed
#check law
#check everyWord
```

A source policy may contain every word, with unbounded repetition and arbitrarily many classes. Fix any finite budget d on its total fresh vertices. At any source parent allowance, transfer to a target allowing two or more parents holds exactly when the old cap is below two or the target contains no mixed word. The target fresh count is unrestricted. This removes the length assumption in [the earlier result](HISTORYLONG.md).

## The counterexample

Two old sites 0 and 1 have zero self costs. Both reach a hidden common candidate 2 at cost d + 1. On one side, raise only the cost from 0 by one. All source observations agree. For a nonempty word of length N, every sum to 2 is at least N times (d + 1). Every sum to another candidate is at most N times d, since paths down fresh parent lists cannot revisit vertices. If there is no other common candidate, both sides agree on feasibility. The same argument applies after ordered maximal reduction. The empty word is handled separately.

The old pair [0,1] changes its optimum score by one, which unrestricted binary continuations can expose from any mixed target pattern. One fixed history pair works simultaneously for all word lengths at a given d. The pair depends on d.

## Scope and replay

The general `all` theorem assumes a nonfresh distinguished candidate, expensive old paths to it and zero old costs elsewhere. Both rows preserve feasibility and all costs outside that candidate. Parent degree is unrestricted in this lemma. The universal transfer result instantiates it with bounded unit rows.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryDeep.everyWord
python3.13 -B research/lean/historydeep_controls.py
```

The graph controls use two private paths meeting at a sink and one hidden shortcut deletion. Longer binary schedules introduce a fresh competitor tied on one side. These finite checks include hidden intermediate candidates. The current proof concerns abstract rows. Only the rank pattern acquisition uses a disposable Vepo fixture.
