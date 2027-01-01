# One bit steers two rows

Use the caller's ordered [alternatives panel](ALTERNATIVES.md) of 1 to 4096 rows. Each probe passes when its saved syntax flag agrees with its expected flag. A row passes if either pair of probes passes both checks.

```python
from reads import Source
from switch import prepare, verify
from witness import Probe

panel = tuple(tuple(Probe(Source("b" * 64, f"input{i}{j}.py")) for j in range(4))
              for i in range(7))

def clean(delta, paths):
    return dict.fromkeys(paths, False)

worker = prepare(panel, clean)
assert len(worker.hint) == 4 and worker.sources == 7
checked = verify(panel, worker.hint, clean)
assert checked.passed == (True,) * 7
assert checked.sources <= 21
```

Omit the fixture callback to use Vepo syntax from the assigned Slot. Supply full immutable IDs and ordinary nonexecutable Python paths. Each side has its own cache keyed by ID and path, applying expectations after retrieval. The caller binds the panel independently. Only transmit the hint. A stale or fabricated hint can raise `Rejected`. A returned answer always has a certificate in the verifier's own reads. Adapter failures propagate.

For t rows, the worker reads t positions in at most two waves. The verifier reads at most 3t in three waves. This includes the cost on bad guidance. The message uses ceil(t/2) bits. Adjacent rows may split their six reads unevenly. Logical requests are counted before deduplication. A wave can use multiple calls for different IDs or chunks of 64 paths. The cap on combined work is the same as reading all positions directly. The separate budgets matter when verification is more expensive or work can be assigned to different parties.

## Exact instructions for a pair of rows

Write the two rows as ab OR cd and ef OR gh. Read a first. Send e when a is zero, and the complement of g otherwise. Let m be the received bit. The verifier reads h when m is zero or f when m is one. Call this answer v.

* If v differs from m, read a in wave two. In wave three read c,d,g plus one more position. Take b if a is one. Otherwise take e for m zero or h for m one.
* If v equals m, read b,e in wave two. When e equals m, take c,d and include a if b is one. When e differs, take f for m zero or g for m one, together with a if b is one or c,d if b is zero.

The final check requires a pair of observed ones or an observed zero in each pair. For an odd final row, send a. If predicted zero, read a then c,d. Otherwise read b and follow with a for a one or c,d for a zero. The exhaustive test covers both hints on every possible single row and pair. The rule depends only on local bits, so the same check applies independently across an arbitrary panel within the size limit.
