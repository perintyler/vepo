# Checking whether more snapshot comparisons can change the diagnosis

An investigation has a fixed tuple of ordered full Delta IDs. Each label
is a binary observation that changes once among those snapshots. A hypothesis
gives a transition per label and one shared set of at most f possibly faulty
snapshots. Every comparison incident to that set can report arbitrary bits.
The fault set can include a snapshot that always answers truthfully.

Read all pairs touching any of at least min(n,2f+1) distinct anchors.
The callback below simulates immutable comparisons for illustration.

```python
from anchor_audit import request, verify

history = tuple(f"{i:064x}" for i in range(5))
anchors = (0, 1, 2)
values = dict(zip(history, (0, 0, 1, 3, 3)))
pairs = request(history, anchors)
answers = tuple(values[a] ^ values[b] for a, b in pairs)
check = verify(history, anchors, answers, labels=2, faults=1, max_work=104)
assert check.status == "open"
assert check.witness.pair == (3, 4)
assert check.witness.required == 0
```

Supply one integer mask per pair in request order. Bit h is set when label
h differs between the two snapshots. Propagate observation failures.
Use the same IDs and label order for every comparison. The verifier
checks the logical implications of these observations. It cannot
authenticate their provenance or the single-change assumption.

* **complete** means every full table consistent with the promise gives
  the same joint set of hypotheses. Several possible explanations may remain.
* **open** provides a missing comparison by indices. A partial explanation
  with fixed_support forces its required mask. Another with free_support
  allows any mask. Their possible full tables differ. The witness describes
  a counterfactual distinction and does not guarantee that one additional
  read will finish diagnosis.
* **inconsistent** means no explanation within budget fits the given flags.

## Limits

Require 0 ≤ f < n. For r anchors, request returns m = rn − r(r+1)/2 pairs.
The verifier charges (2^(f+2) − f − 3)(m + 3n + 2) before searching.
This bounds the conflict scans and candidate visits across a binary
branch tree per possible first honest anchor. Size the allowance for
your resources. Input validation, bookkeeping and mask widths are extra.

Relative to an honest anchor, a label can differ only on one side of
that anchor and stays different farther out. Each violation excludes
at least one endpoint from the honest set. Once a support works, every
superset up to the budget works as well. Two possible supports have a
common honest anchor if there are unread pairs. Through that anchor they
predict the same flag on every missing pair honest in both. Thus it
suffices to compare which missing pairs are free to vary.
