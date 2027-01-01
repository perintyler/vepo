# Prefix summaries for a changing panel

An ordered list of syntax probes defines a count of disagreements in every prefix. The index maintains those counts when the caller replaces probes, including their immutable revision IDs or expectations. The full ordered panel determines the meaning of each prefix. Edits address positions in that panel.

```python
from reads import Source
from summaries import Index, plan
from witness import Probe

def clean(delta, names):
    return dict.fromkeys(names, False)

panel = tuple(Probe(Source("a" * 64, f"file{i}.py")) for i in range(128))
index = Index(panel, queries=2, inspect=clean)
assert index.layout.mode == "rotate"
receipt = index.replace({i: Probe(panel[i].source, True) for i in (0, 64)})
assert receipt.waves == ((0, 64),)
assert index.prefix(64) == 1 and index.prefix(65) == 2
```

For real probes omit the fixture reader and use the assigned Slot with literal nonexecutable Python paths and full saved Delta IDs. Use trusted, non-reentrant readers. Each operation deduplicates raw flags by source before comparing individual expectations. An invalid input or failed probe leaves the existing index unchanged. A replacement with the same disagreement bit changes the panel but needs no summary writes. The index is single-owner and executes the reported rounds serially. It provides neither durable storage nor concurrent snapshot isolation.

## Planning without reading files

Call `plan(n, queries, mode)` before any inspection. Choose 1 to 1024 positions n and a positive query budget q dividing n. Each prefix uses at most q records. Let h=n/q. All positions can be updated in h logical rounds by grouping equal residues modulo h. Each summary record has at most one member of any given residue. The plan lists the exact partition for every prefix and the records touched by each position.

* `interval` divides the panel into q contiguous blocks of h. Store all within-block prefixes. The peak write count is h and total memberships are qh(h+1)/2.
* `rotate` uses checkpoints every floor(√h) positions in the first q−1 blocks. In the last block each new position completes one residue class. At the start of each epoch select one representative from every complete class in rotation. Keep the other entries in q−1 fixed summaries, one per remaining member of each class. Each new prefix requires one more record with the representatives and this epoch's arrivals.
* `auto` chooses the smaller peak, then the smaller membership count, then the interval plan. A lower peak can still cost more for a particular edit. To price a workload directly, sum the lengths of `writes[i]` on positions whose disagreement bits will flip. The number of occupied residues bounds the update rounds.

Identical supports share a record. Membership counts measure explicit index incidences. They exclude syntax acquisition, query dispatch, changes to the ordered panel and Python allocation costs. This comparison covers two designs. For small panels the rotating design can lose. Reordering the input list changes the queries and requires a fresh index.
