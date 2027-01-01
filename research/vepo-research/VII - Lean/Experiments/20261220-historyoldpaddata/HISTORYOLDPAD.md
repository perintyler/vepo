# When the target has no parents

```lean
import OldPadLaw
open Envelope Envelope.HistoryOldPadding
#check target
#check law
#check unrestricted
#check collapse
#check pair
```

Assume bounded unit rows and a positive or unrestricted source parent allowance. Only the source has a finite fresh budget d. Transfer to targets with no parents is equivalent to the following two requirements.

* If the exposed cap is at least two and the target policy contains a word using two or more distinct sites, some such source word must fit in d + 2 sites.
* For each target word using at least two distinct sites that fits the exposed cap, some source must supply that word in the sense of HISTORYMUTUAL.md.

Only the original words occur in the second test. Unary targets can require additional projections, as in HISTORYUNARYSOLVE.md.

A source can use extra sites along a fresh chain above the first old survivor. All eliminated inputs still participate in simultaneous removal, even on rows where reach fails transitivity. The first survivor is replaced by the tip. Up to a permutation the remaining survivors are unchanged. With another old survivor present, every feasible winner is old, and the total score shifts by the chain length for every candidate. Ordered survivor equality between histories follows separately from agreement on reach. Empty and singleton lists need no cost argument.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryOldPadding.pair
python3.13 -B research/lean/historyoldpad_controls.py
```

The controls include synthetic nontransitive rows and rank examples from a disposable Vepo graph. The iff concerns the row model.
