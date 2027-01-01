# Collect every readable label

Model one pinned view. Each possible world is a set of readable path names.
A request for a nonempty set of names either returns the complete mapping
of names to stable labels or returns None if any requested name is unreadable.
The caller must support arbitrary subsets. The planner minimizes worst-case
calls and may repeat paths. It treats identical live domains as one world.

```python
from bundles import collect, compile_plan, fixed_plan

worlds = [{"a"}, {"b"}, {"a", "b", "c"}]
plan = compile_plan(worlds)
assert plan.depth == 2
assert len(fixed_plan(worlds)) == 3

available = {"b": "receipt b"}
def probe(names):
    return {p: available[p] for p in names} if names <= available.keys() else None

assert collect(plan, probe) == available
```

For a Vepo experiment, bind the reader and the world model to the same saved
ID and observer. Include target-wide failures if opening the view requires
a missing ancestor. Establish the erasure behavior separately before using
this model. A syntax issue can be a valid label. Do not map arbitrary CLI
errors to missing data. collect checks the keys of successful replies and
repeated observations. An out-of-model failure can still imitate a valid
world. No fault identity, timing, or partial failure payload enters a choice.

## Exact searches

The adaptive compiler stores possible worlds and one bit saying whether the
intersection of all live sets has already been collected. A splitting query
can always request the whole intersection of the worlds where it succeeds.
Success resets the bit. Failure keeps it true only if it was already true
and the intersection is unchanged. A lone candidate with outstanding work
requires one more call.

A fixed schedule must cover each readable (world, path) pair. Its requests
are the columns of all-ones rectangles of the incidence matrix, one rectangle
per request. It suffices to consider intersections of live sets. Enumerate
the requests covering each pair and keep only inclusion-minimal sets of
options. Branch on the pair with the fewest options. Issue every selected
request and union the successful mappings to obtain all labels.

Both searches can take exponential time and space. Use small families.
A charge callback may raise to stop either compiler. It counts selected
search events, without bounding every inner operation or memory allocation.
A stop gives no feasibility decision. No latency or production claim.
