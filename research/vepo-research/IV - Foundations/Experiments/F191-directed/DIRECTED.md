# Producing a hint with one adaptive follow-up

Use the same ordered syntax probes as in [Alternatives](ALTERNATIVES.md). Fix exactly 44 rows independently of the worker. Agreement between a saved fault label and its expected value gives one bit. Each result is (a AND b) OR (c AND d). The worker reads every b and at most one c in a second wave. The verifier uses a fresh cache and at most three probes per row, in three waves. Malformed guidance or an inconclusive result raises `Rejected`.

```python
from directed import prepare, verify
from reads import Source
from witness import Probe

def reader(delta, paths):
    return dict.fromkeys(paths, False)

row = tuple(Probe(Source("a" * 64, name)) for name in ("a.py", "b.py", "c.py", "d.py"))
panel = (row,) * 44
advice = prepare(panel, reader)
assert len(advice.hint) == 42
assert verify(panel, advice.hint, reader).passed == (True,) * 44
```

For actual saved sources, specify full immutable IDs and literal nonexecutable Python paths in the assigned Slot. Omit the fixture reader for Vepo syntax. Bind the panel separately and send only the 42-bit hint. Worker batch metadata can reveal the extra location and is excluded from the protocol. Neither the worker nor its choice of schedule supplies any trusted result. Each side deduplicates raw labels by full ID and path before applying expectations. Logical charges count positions before reuse. Paying for all worker and verifier inspections together can exceed reading every file once.

## Encoding and correctness

Let S be the set of b ones. Label the rows by 1 twice, then 2 through 15 three times each. Compute the XOR of labels in S. For a nonzero XOR, if S has an entry with that label, drop its first such entry and inspect c there. The resulting set T has XOR zero. If no entry can be dropped, use T=S. Send one of these forms.

* For XOR zero use prefix 0, forty free bits of T and the extra c bit (zero if unused).
* For nonzero XOR one the first two positions are both absent. Use prefix 1000 and 38 free bits.
* For other nonzero XORs the three positions with that label are absent. Use prefix 1 followed by the four-bit XOR and 37 free bits.

In each case the omitted four pivot bits are uniquely determined by the required XOR. The four unit labels are a basis. When a unit is absent replace it by its sum with a different unit. The prefix intervals partition all 42-bit strings.

Inside T, b is one, so testing a then b succeeds or discards that pair in one read. Outside T, start with c then d if the extra flag is zero and d then c otherwise. If needed test b then a. A row outside T has b zero unless it is the dropped row. In that row the flag tells which order finds a zero in the second pair immediately if it fails. Each row therefore finishes in at most three probes. Under any hint the verifier checks that it actually observed two passing probes in one pair or a failing probe in each pair.

For arbitrary independent bits a worker using 45 fixed locations would need at least 43 advice bits at the same verifier cap. See the fixed-placement argument in the research report. Aliases or correlations can make actual syntax tasks easier.
