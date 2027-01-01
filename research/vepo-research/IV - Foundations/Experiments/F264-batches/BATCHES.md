# Budgeted checkpoint discovery

Use `batches.py` with `research/foundations` on the Python path. The model is a hidden alternating order of side changes across one checkpoint. Two disjoint ordered tuples A and B each contain 1–8 named actions. The supplied passing endpoints are A followed by the checkpoint then B, and B followed by the checkpoint then A. For any queried order, take the symmetric difference of A and the actions before the checkpoint. We assume a check passes exactly when this set is a prefix set of the hidden word, which alternates starting with A.

```python
from batches import discover, plan

a, b = tuple("abc"), tuple("xyz")
hidden = "byazcx"
prefixes = {frozenset(hidden[:i]) for i in range(7)}

def check(orders):
    return tuple((set(w[:w.index("|")]) ^ set(a)) in prefixes for w in orders)

steps = plan(3, 2, width=6, budget=10)
assert [step.work for step in steps] == [6, 4]
fast = discover(a, b, "|", check, 2, width=6, budget=10)
assert fast.word == tuple(hidden)
proof = discover(a, b, "|", check, 2, audit=True, width=8, budget=14)
assert proof.audited and proof.route.connected and len(proof.passed) == 7
```

Each callback receives an immutable tuple of complete candidate orders and returns an equally long tuple of Booleans in matching order. It can run the checks independently. Width limits orders per callback. Budget limits total orders. Both caps default to 15000 and are checked before any callback. A failed preflight or inconsistent reply raises ValueError. Callback exceptions propagate. There is no built-in execution, retry or inference about costs per order.

For h unknown actions in each group, one batch resolves t positions from each end. The planner considers every t from 1 through h. Ranks in a batch are relative to the remaining middle. In fast mode it checks depths t,t−2,… from both ends, using all odd ranks when finishing the middle. Between hits two ranks apart, one action of each group was added and their order follows from parity. A last pair is free. With audit enabled every depth through t is checked on both ends, including the last pair. Duplicate ranks are counted just once. A rank k uses binom(h,ceil(k/2)) binom(h,floor(k/2)) orders. Dynamic programming over h and remaining rounds minimizes total checks in this family under the width limit, breaking ties toward smaller first depth. Other protocols can be cheaper.

Fast mode validates a route under the inferred alternating chain. A matching transcript alone cannot establish that promise. In audit mode the route is independently verified using [the strongest compatible model](PASSING.md) inferred solely from the endpoints and positive orders. Each intermediate number of flips is witnessed, the sets are nested, and a single membership change lifts to a safe route. This certificate assumes fixed deterministic forbidden prefix patterns with at most two free actions, truthful positive checks and the supplied passing endpoints. The audit may reject a more general checker even if a route exists. The certificate makes no claim about schedules outside this model.

The returned `route.swaps` are zero-based adjacent swap indices starting at the first endpoint. The first two entries of `passed` are the endpoints. No repository data or Vepo configuration is modified.
