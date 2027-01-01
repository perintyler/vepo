# Budgeted verification histories

A change is applied once, after all its prerequisites. A request specifies changes that must be present and others that must still be absent. Unlisted changes are irrelevant to that request. Give the planner the outstanding requests after accounting for any independently justified receipts. The caller determines which local patterns need checking.

```python
from histories import Need, plan, verify

# Changes 0 and 1 may run in either order. Change 2 depends on both.
requires = ((), (), (0, 1))
needs = (Need((0,), (1,)), Need((1,), (0,)), Need((2,), ()))
assert plan(requires, needs, 1) is None
result = plan(requires, needs, 2)
assert verify(requires, needs, 2, result) == 3
for history in result:
    for checkpoint in history.checks:
        applied = history.order[:checkpoint.prefix]
        assert all(set(needs[i].present) <= set(applied) for i in checkpoint.requests)
```

Use tuples throughout. Change indices and request indices start at zero. A checkpoint prefix is the number of applied changes, possibly zero. Supply 1–128 changes, up to 12 requests and a nonnegative integer history limit. An infeasible limit returns `None`. Cyclic prerequisites or individually unreachable requests raise `ValueError`. Zero requests require no histories.

The objective counts inspected states. Passing through other states and coordinating histories are free. If a forbidden change in request i is a prerequisite of a positive change in j, or is that change itself, i must be inspected strictly earlier than j on the same history. Create that directed edge. Within a history these edges must be acyclic. Their longest path in vertices is a lower bound on inspections. Removing all current sources at once repeatedly meets that bound. At each step apply the cumulative prerequisites and positives of the removed requests. A newly forbidden change would contradict the removal order. A subset dynamic program minimizes the sum over at most the given number of histories. Its worst-case work is exponential in the number of requests. Equal-cost choices need not use the fewest histories.

`verify` checks the actual order, prefix, history cap and unique assignment of every request without rerunning the optimizer. It checks feasibility only. The argument assumes a request can be served whenever its local state matches. Previous inspection failures, mutable tools and path-dependent effects can violate that assumption.

## Reading pinned sources

In the intended Vepo Slot, pass a tuple of `(before, after)` pairs of `reads.Source` to `collisions(requires, needs, limit, result, alternatives)`. Each source names a full saved Delta ID and a literal relative Python path. Different paths may represent alternatives for one logical module. The adapter validates the full plan and source formats first, then calls `vepo read` and checks the returned revision, path and nonexecutable mode. Only selected sources are resolved. A lookup or parse failure aborts the audit. Use trusted source sizes.

The output in request order lists public top-level function, async function and class names declared by multiple slots in that request's scope. Names starting with an underscore are ignored. This deliberately narrow check models flattening the selected modules into one namespace. It ignores imports, assignments, nesting and runtime behavior. It never executes source, creates a Delta or materializes a merged tree. The adapter reuses immutable parses within one call. Since projection reads are available directly, the number of physical reads can differ from the planned state cost.
