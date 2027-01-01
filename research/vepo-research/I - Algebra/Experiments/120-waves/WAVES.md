# Undo without transient line changes

Use UNDO.md with independent switches and a fixed order of named atoms.
Given starting and desired sets of active jobs, flip each differing job
once. Measure the total number of individual line visibility changes
across all intermediate images. Each emitted Switch delta counts once.
The direction of time in a historical replay is a choice here. We have
no guards requiring a particular prefix to be executable.

## An exact order from local signs

The symmetric difference of visible ID sets at the endpoints is a
lower bound H even with extra flips. A line with at most one switch
changing attains its contribution to H automatically. With both
switches changing in opposite directions its two local conditions
both rise or both fall, so again only one visibility change occurs.

With both jobs turning off, require the creator before the killer.
With both turning on, require the killer before the creator. In
either case both endpoints hide the line. Violating this order
temporarily exposes it at a cost of two. These arcs form two disjoint
DAGs, one following chronology and one reversing it. Thus the exact
cost of a permutation is H plus twice the summed weights of backward
arcs, where weight counts the affected IDs. In particular H is always
attained, and its minimizers among these permutations are exactly the
linear extensions. Their transitive closure of required arcs is the
least partial order guaranteeing minimum output, since incomparable
pairs can be ordered either way. The cover relations suffice.

Call schedule(history, start, target). The result contains one order,
the aggregated arcs, the minimum, and earliest parallel layers.
covers() uses descendant bitsets to remove implied edges. No chain
can put two members in a single layer if all internal orders must be
safe, and one plus the maximum predecessor level attains this height.
Unlike a global barrier after each layer, the cover graph allows every
linear extension. Simultaneous atomic batch observation would erase
the intermediate cost entirely and is a different contract.

## Fixed parallel depth

A phase assignment permits adversarial serial order inside each phase.
worst(waves) charges two extra changes for every arc whose tail is
in the same or a later phase than its head, per unit of weight. This
bound is attained by reversing a topological order within each phase.
Equivalently minimize weight of edges removed to make the remaining
DAG fit the height limit. Indeed strictly advancing arcs fit, and any
fitting subgraph has an earliest-layer assignment respecting its arcs.
Keep the weights on **all** original arcs when optimizing this loss.
A transitive reduction alone loses the prices of redundant constraints.

Already for two phases the decision problem is NP-complete. This is
the directed cut objective on an acyclic graph, related to
[Directed maximal-cut problems](https://doi.org/10.1016/0020-0190(82)90125-9).
For a direct reduction from Max-Cut orient each undirected edge u,v
from earlier to later in a fixed ordering. Add two copies of that arc
and a private source pointing to u and a private sink pointed to by v.
Use any topological order as history chronology, one temporary atom
per arc, and turn all jobs off. Sources can always go first and sinks
last. Writing x=1 for first phase, the four arcs contribute

    2 x_u (1-x_v) + (1-x_u) + x_v = 1 + [x_u != x_v]

strictly advancing arcs. Thus for M input edges optimum worst work
is 6M minus twice the maximum cut. A phase assignment is verifiable
by the formula. Sol waves independently supplied this construction.

bounded(count) computes an exact optimum over at most count phases.
It first returns the safe layers if they fit, or a single layer for
a unit budget. Otherwise sweep topologically. Retain just the phases
of earlier jobs still incident to future jobs. Assign the next phase,
charge newly completed arcs and forget values with no remaining uses.
Minimize accumulated weight per surviving state and break ties by
the prefix phase digits. Every extension has identical additional
cost from states with the same live values, proving the recurrence.
With h phases and w peak live jobs this tests at most h^(w+1) choices
per job, plus polynomial work per choice including witness integers.
The default width limit 14 raises on overflow. It is a width guard,
not a guarantee that large h will fit memory. These functions plan
changes in one file model. No duration or concurrent runtime is implied.
