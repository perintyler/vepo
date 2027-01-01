# Discover two new traces per wave

An input is a nonnegative n-bit integer. A cell fixes the bits in mask to value and returns an opaque label. The oracle must be a stable partition of the whole cube into disjoint subcubes. This is a conditional model of trace reuse. The code does not infer the partition promise from software, or certify results on unqueried inputs without that promise.

```python
from trace_pairs import Cell, discover

calls = []
def observe(points):
    calls.append(points)
    return [Cell(3, x & 3, (x & 3) ** 2) for x in points]

cells = discover(100, observe, possible=lambda k: k % 2 == 0)
assert len(calls) == 2 and {c.label for c in cells} == {0, 1, 4, 9}
```

The callback receives one tuple of independent requests per wave and returns the same number of replies in order. The caller chooses how to execute the batch. Every returned point must lie in its reported cell. The scheduler checks this, pairwise disjointness, total volume and final count consistency. Unknown or unavailable observations must stop the run. No erasure semantics are built in.

The optional predicate possible(k) must include the actual count. Knowing only its parity suffices to finish in ceil(k/2) waves with exactly k calls. Without advice the same call bound holds, with as many as k waves. A false predicate can cause a repeated probe before rejection. Use the default when uncertain.

## Selecting two points

Compute the hull of the uncovered inputs by summing dyadic volumes conditional on each individual bit. If the hull contains no covered point, the remainder is a cube. Take its two antipodes if advice excludes a single remaining cell. Otherwise take one point.

If a returned cell meets the hull, consider its fixed literals in order. Each literal separately extends to an uncovered point. Binary search the first prefix with no such extension. Probe an uncovered extension of the preceding prefix and an uncovered extension of the last literal. Any cube containing both includes a point matching the blocked prefix. Thus they force different new cells even without advice. Complete each partial assignment one bit at a time by taking the less covered side. Only fixed-bit incidences affect the decision.

At j acquired cells with S total literals and maximum codimension d, planning a batch uses O(1+S+j log(d+2)) integer and dictionary operations including two disjointness checks against prior cells. Mask operations involve n-bit integers. Volume numerators use O(d+1) bits. There is no table indexed by the 2^n assignments. Dictionary and arbitrary-precision integer costs matter in practice. Oracle time is outside this bound.
