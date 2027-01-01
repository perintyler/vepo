# Reordering changes while keeping every prefix safe

Represent a schedule as a tuple of distinct action names, each executed once. Some actions are checkpoints with a fixed order. Each forbidden pattern gives names that must be present and names that must be absent to trigger a violation. For example, requiring a reader rollout to occur between two migrations gives two rules.

```python
from reordering import Schedule

start = ("cleanup", "alpha", "reader", "beta")
target = ("beta", "reader", "alpha", "cleanup")
rules = (
    (("reader",), ("alpha", "beta")),
    (("alpha", "beta"), ("reader",)),
)
model = Schedule(start, ("reader",), rules)
result = model.plan(start, target)
assert not result.connected
assert model.verify(start, target, result)
```

Here the two endpoints are legal. Cleanup can move freely. Exchanging the migrations around the reader requires an intermediate violation, so the result contains a partial path ending at an obstruction.

## Using the planner

Supply 1–48 distinct nonempty string names and up to 512 patterns. Every pattern may involve any number of checkpoints and at most two other names. Both sides of a rule are tuples without duplicates. They must be disjoint. A prerequisite A before B is represented by `(("B",), ("A",))`. The model checks the empty and complete prefixes too. Unsupported inputs or illegal endpoints raise `ValueError`. A schedule that satisfies this supplied model still needs its actual software checks.

Each integer i in `result.swaps` exchanges positions i and i+1, indexed from zero. When `connected` is true the path reaches the target. Otherwise the partial path ends where no action can legally move one checkpoint toward its destination by passing its neighbors in the gap and crossing that checkpoint. `verify` checks every swap and the destination or obstruction. It raises on an illegal step and returns false for a legal path with an unsupported conclusion. It does not verify optimality.

The default planner prefers moves that remove inversions with the target. With several checkpoints this preference can waste swaps. Use `shortest=True` for a minimum-length route. If a detour needs optimization, the exact search admits at most 12 actions and 20,000 memoized schedules. It raises on exhaustion. The unrestricted reachability check still runs first. The implementation has no storage or deployment side effects.

## Why the obstruction works

For each action record which checkpoints follow it. These bits are nested. In a gap between checkpoints, the active rules reduce to prohibitions on at most two actions. Check both endpoints of each gap. Inside it, a rule against B present while A absent requires A before B if both execute there. Cycles exclude their members from executing in that gap. These exclusions and endpoint checks all have clauses of at most two literals. Every satisfying gap assignment lifts by ordering actions topologically in each gap.

Between legal endpoints, any path induces a legal sequence of first flips of differing bits. Every relevant two-literal clause requires one new literal to become true before another goes false. A single allowed flip can be executed by moving that action to the boundary and exchanging it with the checkpoint. A precedence blocking that move would violate a boundary condition before or after the flip. Within fixed gaps, insertion sort to the target crosses only incomparable actions. This proves reachability and explains why an unsuccessful partial route is conclusive.

The exact search tries each order of these crossings, caching intermediate schedules. For any pair of ordinary actions moving in the same direction, the first of them to cross each shared checkpoint determines their relative order at that moment. Include their initial and final order. Any path pays at least one swap per change of order in this sequence. Moving straight to the boundary pays exactly those changes. Passing another action either sets the order at that shared crossing or permanently separates them on opposite sides. Sorting final gaps pays the last necessary changes. This gives a shortest path without repeated checkpoint crossings, even when some ordinary actions must swap twice.

For background on Boolean flip paths see [Mouawad et al.](https://doi.org/10.1007/978-3-662-47672-7_80).
