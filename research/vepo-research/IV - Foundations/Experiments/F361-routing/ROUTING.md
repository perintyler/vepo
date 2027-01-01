# Can these module versions be deployed safely?

Each module selects one local configuration. A configuration delegates to one other
module or terminates at a shared sink. Every chain must terminate. An undirected
local transition graph describes which versions can replace one another directly.

For example, module zero initially uses module one. In the final state the direction
is reversed. Both endpoints work, but changing module one first creates a cycle.

```python
from routing import Routing

g = Routing(targets=((1, None), (None, 0)), edges=(((0, 1),), ((0, 1),)))
start, goal = (0, 0), (1, 1)
assert g.reachable(start, goal)
plan = g.batch(start, goal)
assert plan.order == (0, 1)
assert not plan.independent
assert g.batch(start, (1, 0)).independent
```

Run with `research/foundations` on the Python import path. All inputs are tuples.
Indices start at zero. `targets[i][s]` names a module or the sink `None`.
`edges[i]` holds pairs of distinct local indices. Separate versions may share a
target. Self-delegation, malformed inputs, invalid endpoints and requests for
nonadjacent batch changes raise `ValueError` (including `graphlib.CycleError`).

## Two different questions

* `reachable` allows detours through extra local states, even at modules whose
  endpoints agree. `component(start)` lists the reachable states per module.
  A selection from these sets is reachable exactly when it also passes the
  termination test. The decision procedure does not produce a shortest migration.
* `batch` checks a single proposed publication. For an atomic write, endpoint
  validity and local adjacency suffice. For serial publication follow the returned
  order, which installs final dependencies first. The flag `independent` is true
  exactly when every subset of the proposed changes works. A directed cycle in the
  union would be realized by picking the indicated version at each cycle vertex.

## Why local pruning suffices

Remove any option whose target cannot possibly reach the sink while avoiding the
source module. Then keep only local options connected to the starting choice.
Repeat until stable. Neither deletion can eliminate any step of a valid migration.

Conversely, build a surviving goal from the sink outward. Follow a local path to
each required state. If a proposed target currently depends on the changing
module, first reroute that target out of the module's subtree. A surviving route
out exists by the deletion test. Install it backwards up to the target. A blocked
step on this route can itself be resolved inside a strictly smaller subtree,
since the original subtree root and all outside pointers stay fixed. The installed
suffix already escapes, so it is preserved. Induction resolves every such step.

With n modules, S local states and E listed links, a pass costs O(nS + E)
using reverse reachability and local searches. At most S strict passes occur.
The model requires explicit configurations, reversible local transitions and
one outgoing dependency per version. Multiple simultaneous dependencies, runtime
side effects and mixed readers spanning several publications need separate checks.
This offline research module performs no writes to Vepo.
