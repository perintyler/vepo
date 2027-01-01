# What do passing schedules establish?

Assume fixed deterministic rules on prefix membership. A rule can refer to any number of ordered checkpoints but to at most two other actions. Every schedule in the evidence must have passed at every prefix, including the initial and final states. Each action occurs exactly once. The library accepts these claims as input. It cannot check that the operational system actually has this behavior.

```python
from passing import Panel, design

free = ("install", "migrate", "cleanup", "index")
chain = ("review", "release", "audit")
proposed = design(free, chain)
# For this example assume all proposed histories passed.
panel = Panel(free, chain, proposed)
assert panel.obstruction() is None
model = panel.strongest()
a, b = proposed[:2]
route = model.plan(a, b)
assert route.connected and model.verify(a, b, route)

limited = Panel(free, chain, proposed[:1])
example = limited.obstruction()
assert example is not None and not example.route.connected
```

## Two different questions

For universal connectivity ask `panel.obstruction()`. A result of `None` guarantees every compatible rule system connects every pair of its own legal schedules by legal adjacent swaps. Otherwise the returned `forbidden` patterns describe one compatible system in which the returned start and target are disconnected. The planner verifies both the passing histories and the obstruction before returning. This counterexample describes what the evidence leaves open. It cannot tell which rules are actually present.

For a path between two particular passing schedules include both in the panel, then use `panel.strongest()` and the [reordering planner](REORDERING.md). This model forbids every unobserved pair pattern in each gap. With at least two free actions that also covers unary rules. Any route it accepts works under every compatible system. A blocked result demonstrates impossibility in that strongest system. Specific endpoints can have a guaranteed path even if the universal test fails.

## How the test works

At a checkpoint, each action has a column of bits saying which histories have performed it. If two columns are complementary, a compatible rule can require exactly one of those actions at the checkpoint. Otherwise consider actions with identical columns. On either adjacent gap, a precedence from x to y is available when no sampled prefix there contains y without x. A cycle of such precedences forces equal membership at the checkpoint. A cycle lying entirely in an exterior gap can only force one fixed value. When no class member was seen executing on that exterior side, a single edge on the other side suffices since its reverse is available outside.

These tests are exhaustive by the two-literal projection in REORDERING.md. A variable strongly connected implication class either equates opposite signs or contains a same-level cycle. Reverse nesting implications arise from within-gap cycles. The witness uses only the offending pair or cycle. For a cycle place the free actions at opposite extremes, respecting the assigned exterior precedences by topological sorting.

Use tuples of distinct nonempty names. At least two free actions, one checkpoint and one passing history are required, with at most 48 actions total. Only the strongest-model compiler may need more than the 512 rules supported by Schedule, in which case it raises. The universal test remains available.

## Choosing histories before inference

`design` gives a sufficient panel if every proposed order passes. It uses binary action indices or aligned executions in each gap, with opposite orders inside the middle gap for two checkpoints. For independent agents, agree on the same ordering of free action names and have each agent independently sample a uniform integer mask with `(len(free)-1).bit_length()` bits. Call `parity(free, checkpoints, mask)` to choose its history. A common ordering is essential to the sampling law. For a power-of-two action count and at least two checkpoints, the parity policy maximizes success at the minimum number of rows among identical independent policies that place all actions at the two extremes. Intermediate placements or distinct assigned roles are outside that optimality claim.
