# Sample menu edits with local duplicate removal

```python
from random import Random
from frontier import Trace
from segments import Segments

sites = [(b"a", b"ab"), (b"bc", b"c"), (b"0", b"1")]
plan = Segments(sites, length=4, limit=3, cuts=[1, 2])
assert plan.paths == 4 and plan.multiplicity(b"abc0") == 2

def observe(probes):
    for p in probes:
        yield Trace(((3, 1 << 48, p.text[3] == 48),), p.text[-1:])

run = list(plan.waves(observe, Random(59).randrange))
assert {r.trace.label for wave in run for r in wave} == {b"0", b"1"}
```

Follow [the ordered trace protocol](FRONTIER.md). Each reply must include the entire path in a fixed deterministic tree of unary byte tests. The sampler returns an original occurrence witness for the text. A text's label and path must depend only on its bytes. The supplied observation function is responsible for reporting failures. Empty languages yield no requests.

Cuts count sites before each internal boundary. The sampler retains every distinct tuple of block strings of the requested total length, once each. It samples a uniform tuple within each exposed prefix given independent uniform integer ranks from randrange. Cut ambiguity can still favor some texts. A witness uses the first compatible original history and can have different boundaries than the sampled tuple.

- `paths` counts all retained tuples before restrictions.
- `multiplicity(text)` counts tuples yielding those bytes.
- `offset_paths` counts feasible boundary sequences using lengths alone. It bounds every multiplicity, even under later byte restrictions.
- `width_product` multiplies the numbers of possible positions of individual cuts. This upper bound on offset_paths can be exponentially loose.

With cuts omitted, dynamic programming minimizes width_product, then block count, then the ordered cuts. The cost of each boundary depends only on feasible prefix and suffix lengths. This objective can miss a plan with fewer paths. Pass an empty list to require one block. For an infeasible total length the plan skips compilation and reports zero counts.

The positive limit applies to each local deterministic graph for one block and emitted length, counting its start state. Dead history branches are removed before determinization. A requested partition that cannot fit, or an automatic search with no feasible partition, raises OverflowError before dispatch. This cap leaves the original history graph, subset contents, all copies for feasible offset pairs, transitions and search work unbounded. The planner can inspect quadratically many site intervals. Explicit cuts skip that search.

Each wave gets exactly one new trace per pending prefix. Total probes equal the number of reachable traces. For P positive paths, expected waves are at most 1 + 2 log base 3 of P by the weighted path bound, assuming the observer was fixed before the draws. With one feasible offset sequence, the law is uniform over distinct texts. Multiple sequences can also give uniformity if every text has the same multiplicity.
