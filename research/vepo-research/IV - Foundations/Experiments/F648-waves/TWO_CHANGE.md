# Two changes per label in disjoint comparison waves

Given at least eight ordered full Delta IDs, each binary observation may
change zero, one or two times. Each snapshot may touch at most one wrong
comparison. Several bits wrong on the same pair count together. The
scheduled pairs within any one wave use disjoint snapshots, so those
comparisons can run independently even under endpoint exclusivity.

```python
from two_change import schedule, decode

history = tuple(f"{i:064x}" for i in range(15))
waves = schedule(history, max_pairs=27)
assert [len(w) for w in waves] == [6, 7, 7, 7]
# One temporary label and one persistent addition, with a faulty pair.
values = {h: int(2 <= i < 9) + 2 * int(i >= 6) for i, h in enumerate(history)}
bad = waves[0][0]
answers = tuple(tuple(values[a] ^ values[b] ^ (3 if (a, b) == bad else 0)
                      for a, b in wave) for wave in waves)
result = decode(history, answers, labels=2, max_work=1760)
assert result.discrepancies == (bad,)
assert [(i + 1, x) for i, x in enumerate(result.gap_masks) if x] == [(2, 1), (6, 2), (9, 1)]
```

Replace the example's simulated answers with integer difference masks
in the same tuple and pair order. Bit h is one when label h differs.
Keep label order fixed. Propagate observation failures. The module does
no I/O and cannot check provenance. In the result, gap_masks[i] gives
the bits changing between snapshots i and i+1. Initial label values
are unobservable. Discrepancies list the pairs inconsistent with this
unique solution. None means the replies violate the model.

## Why independent groups suffice

Fifteen anchor comparisons on eight positions resolve the 29 possible
binary anchor histories up to complementation. The implementation
tests these possibilities in parallel across bits using integer masks.

Other positions form groups of six, seven or eight vertices, with one
position per anchor gap and at most one before the first anchor in
each group. Each group needs only its own replies and the recovered
anchor values. A disagreement between two candidate assignments
requires at least two changes combined inside a gap, and at least one
before the first anchor. A budget of four combined changes allows at
most two disagreements. For any one or two differing vertices, some
vertex has at least three comparisons across the boundary. Two competing
histories together allow only two errors there. This proves uniqueness.

The small remainder uses three comparisons per position against anchors
and a majority vote. The final pass checks both the global number of
changes per bit and the joint incident error counts.

## Cost

The layout minimizes remainder first, then total pairs, among the
specified block counts. For n ≥ 38, four waves always suffice, costing
at most ceil(12n/7)+2 pairs. Four waves are necessary for fixed panels
under endpoint exclusivity. With three waves every vertex would need
degree three to protect singletons. Any edge between such vertices
would then fail to distinguish a pair of changed positions. For shorter
histories this schedule uses four or seven waves.

With g groups, decode charges (640(1+g)+32n) times the number of
64-bit words per mask, rounded up per mask. This covers the candidate
comparison visits, direct votes and final checks. A conservative bound
can substitute floor((n−8)/6) for g. Input validation, mask bookkeeping,
allocation and the actual observations cost extra. Python processes
the groups sequentially.
