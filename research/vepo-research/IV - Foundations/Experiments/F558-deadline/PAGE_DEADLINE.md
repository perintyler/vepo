# Choosing a deadline for a packed chain review

Use the same raw page map and hazard rule as PAGE_CHAINS.md. A batch
contains pages that can be acquired independently before the next decision.
The quoted limit is a safe number of page reads across all batches, with
each page purchased at most once. Storage counts the pages in the map.
The unrestricted field gives the optimum with arbitrary feedback.

Run with Python 3.13 in this directory.

```python
from page_chains import pack
from page_deadline import quote, inspect

shape = (8, 8, 8)
layout = pack(shape, 3)
bounds = quote(shape, 3, waves=3)
assert bounds.storage == 16
assert bounds.limit == bounds.unrestricted == 11
changes = {(0, "A", 3), (0, "B", 3)}
snapshot = [tuple(site in changes for site in row) for row in layout.pages]

def fetch(batch):
    result = {}
    for p, sites in batch:
        if sites != layout.pages[p]:
            raise ValueError("page map changed")
        result[p] = snapshot[p]
    return result

receipt = inspect(shape, 3, 3, fetch, budget=11)
assert receipt.witness == (0, 3, 3)
assert receipt.batches <= 3
```

A reader must bind the page map and the values to fixed revisions.
Return exactly the requested page numbers and a boolean tuple in site order
for each. Raise on missing observations. A witness gives a chain and two
changed positions with the A position at least the B position. On success
the returned cuts certify that every forbidden pair has an unchanged site.

With one wave buy everything. Otherwise short chains finish in the first
batch. Longer chains with a remainder use the first batch for pooled ends,
while aligned chains begin their middle immediately. A hit can require
one final batch of opposite partners. If the middle has q full chunks per
side and t waves available, buy up to ceil(q / (2t − 1)) chunks from each
outer end at a time. The final small middle is read in full.

Three waves on this layout always fit the best two-wave read budget over
all raw single-copy layouts with the same page capacity. A particular
deadline quote may be conservative. These guarantees exclude building
and validating snapshots, physical latency, retries and metadata.
