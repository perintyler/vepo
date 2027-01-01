# Planning verification as revisions arrive

The offline planner assigns three new file IDs per event. Start with three events, then append one event at a time. Event i owns IDs 3i, 3i+1 and 3i+2. The caller maps paths to those IDs and owns the baseline. Repeated edits to an existing file change its comparison bit without appending a new file.

```python
from revision_layout import RevisionLayout

layout = RevisionLayout()
for _ in range(7):
    layout.append()
view = layout.snapshot()

# Simulate a stable snapshot and the answers from maintained records.
changed = {0, 2, 9, 11, 16, 22, 25, 27}
bits = tuple(int(i in changed) for i in range(30))
counts = tuple(sum(bits[i] for i in row) for row in view.groups)
plan = view.plan(counts)
parities = tuple(bits[i] ^ bits[j] for i, j in plan.pairs)
direct = tuple(bits[i] for i in plan.sites(parities))
assert plan.decode(parities, direct) == bits
```

## Record and read order

Each entry of `view.groups` gives the three file IDs in one count record. Its index is the persistent record ID. `view.pairs` lists all XOR addresses as increasing pairs of file IDs. Each file contributes to one count and at most one XOR. Files introduced together never share either record.

Hold the layout and site statuses fixed from the count stage through decoding. Supply exact integer counts from zero through three in physical record order. In the first extra batch read just `plan.pairs`. In the second read the file IDs from `plan.sites(parities)`. Supply tuples of integer bits in request order. Empty requests use empty tuples. The decoded result is in original file ID order. Malformed or inconsistent replies raise `ValueError`. A valid transcript cannot certify snapshot freshness.

## Growth and cost

The layout repeats three-event blocks followed when needed by a tail of four, five or eight events. A block uses one or two complete graphs of up to four count records. The planner selects a triangle of mixed groups (counts one or two) in each such graph when possible and applies [the triad decoder](TRIAD_PLAN.md). Other mixed groups need two direct reads each. With m mixed groups and t selected triangles, verification after counts costs 2m−t binary reads when XORs are already maintained.

The suffix permutations match old and new rows by shared events, then preserve as many pair records as possible among the optimal ownership assignments for these fixed block designs. Each append considers at most eight existing events. It moves at most five existing files between records and adds or removes at most fifteen pairs combined. `append()` returns the earliest event index in the affected suffix. This index is in event order. Record IDs can be permuted. Rebuild affected summaries between snapshots, or recompute all summaries from the new snapshot. The planner does not store file contents or update a persistent index.

Appending takes amortized constant work. Materializing a snapshot, planning and decoding each use linear work and space. The model prices binary observations and assumes complete groups of three new files. It does not predict wall time. Run `python3.13 -B -m unittest discover -s research/foundations -p test_revision_layout.py` from the repository root and put research/foundations on PYTHONPATH for the example.
