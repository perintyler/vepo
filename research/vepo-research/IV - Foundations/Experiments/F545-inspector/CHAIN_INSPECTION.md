# Three rounds of ordered inspection

Use chain_inspection.py when the review rule flags a changed A site at
or after a changed B site. Positions run from zero through size minus one.
All requested observations must compare the same fixed revisions throughout
the inspection. The rule's relevance to a real check is a separate assumption.

Run this example with Python 3.13 from this directory.

```python
from chain_inspection import inspect, price, propose

menu = propose(60, tickets=128)
costs = price(menu)
changed = {("A", 45), ("B", 5)}

def probe(batch):
    return tuple(site in changed for site in batch)

# Fixed ticket for reproducibility.
result = inspect(60, menu, 17, probe, budget=costs.hard_limit)
assert result.witness == (45, 5)
assert result.batches <= 3
```

Each callback receives one complete tuple of distinct sites and returns a
tuple of boolean change flags in the same order. Unavailable data must stop
inspection. The result uses the same format as reuse_waves. A witness gives
two observed changed indices. Otherwise the unchanged masks cover every
hazard pair. This guarantees the declared rule alone.

## Reading the price

Draw a uniform integer in range(len(menu.reaches)) independently of the
tape for the expected_upper guarantee. Pass the chosen integer as ticket.
Fixed or adversarial tickets retain correctness and the hard_limit guarantee.
Reserve the full hard limit before reading. Both prices count site observations.
They exclude planning work, metadata, transport and storage.

Row i gives the first and cumulative second reaches from the high A end.
The reflected row gives the low B reaches. On a hit the next batch checks
the remaining possible partners. On no hit through both waves it checks the
middle of both tapes. Empty batches require no callback.

The proposal uses floating point to distribute the tickets. The price uses
integer reaches and an exact rational bound. For each possible depth it sums
the extra reads caused by a single change across tickets, using linear pieces
between the two reaches. If M is the maximum mean excess and D the mean
uninspected middle length after two waves, the bound is size + 2M − D,
capped by the limit for every ticket. Planning uses linear storage and a
linear number of arithmetic operations in the chain length plus ticket count.
