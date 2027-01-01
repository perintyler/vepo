# Inspecting independent chains in fixed pages

A chain contains paired sites A and B at each position. The review rule
flags a changed A at or after a changed B in the same chain. Number chains,
positions and pages from zero. A site is a tuple (chain, side, position).
The bits must be stable throughout the inspection.

Run this example from this directory with Python 3.13.

```python
from page_chains import inspect, pack

lengths = (5, 5, 5)
layout = pack(lengths, 3)
assert (len(layout.pages), layout.limit) == (10, 8)
changed = {(1, "B", 0), (1, "A", 4)}
stored = [tuple(site in changed for site in page) for page in layout.pages]

def fetch(batch):
    result = {}
    for number, sites in batch:
        if layout.pages[number] != sites:
            raise ValueError("stale page map")
        result[number] = stored[number]
    return result

receipt = inspect(lengths, 3, fetch, budget=layout.limit)
assert receipt.witness == (1, 4, 0)
```

Bind the page map and values to the same immutable snapshots. The reader
must check the expected map and revision before returning data. It returns
a dictionary keyed by the requested page numbers, each value a tuple of
boolean changes in page order. Missing observations should stop inspection.
All pages in one batch may be acquired independently. A receipt records the
physical page numbers purchased. It includes either a witnessed triple
(chain, A position, B position), or a cut per chain. All B below the cut
and all A at or above the cut have been observed unchanged.

## Why the middle can move

Store complete middle pages by chain and side. Pack the short chains and
selected ends of the longer chains together for an initial read. The
opposite bits of each selected end must fit on one page, since finding
a mark can require that page. When the leftover bits cross a page boundary,
split the selected ends between high A and low B. Only one of the two
opposite ends can require follow-up. If both selected ends contain marks,
they already give a witness.

For n paired positions and capacity b bits per page, storage is ceil(2n/b)
pages. Worst reads are ceil((n + sum of min(length, b) over chains) / b).
This counts fixed pages of raw changes stored once. Costs for building
the change map, fetching metadata and checking the rule's applicability
are separate. The proof allows unrestricted feedback. This implementation
batches ready pages across chains and makes no latency optimality claim.
