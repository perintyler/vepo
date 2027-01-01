# Identify sparse edits in two batches

This offline index compares a current change set against a fixed baseline. Assign stable integer IDs to tracked sites, such as paths or dependency pointers. Width q is even and at least four. The index has q groups of floor(q/3) sites each. Leave unused positions unchanged. Each site update changes one group counter and one shared parity bit.

```python
from edit_index import EditIndex, ReadPlan

index = EditIndex(12)  # 48 sites
for site in (0, 5, 24):
    index.transition(site, now_changed=True)

# Read 12 group codes, then at most 12 parities.
plan = ReadPlan(index.first_batch())
assert len(plan.addresses) <= 12
assert plan.decode(index.second_batch(plan)) == (0, 5, 24)
index.transition(5, now_changed=False)
assert index.recover() == (0, 24)
```

## Contract

The caller tracks the actual site statuses. Send exactly one transition each time a site crosses between equal to baseline and different from baseline. Further edits to an already changed site that leave it changed require no event. Repeated or lost events can silently corrupt the summaries. The index checks group ranges and some inconsistencies, but it cannot audit the event stream by itself. Serialize updates and use the same stable snapshot for both batches. The plan checks width and reply shapes. It cannot detect every stale or reordered reply.

Recovery is guaranteed for up to three changed sites. Larger sets sometimes work. The decoder raises Unavailable if the requested reads exceed the width, the active groups contain a cycle, or the replies are inconsistent. Fall back to direct inspection of the baseline and current states when recovery is unavailable. This module neither installs a hook nor reads repository data.

## Layout and proof

Split groups into left and right halves. For offset j, pair left group i with right group (i+j) modulo half the width. Their two offset-j sites share one parity address. Each group reports zero, odd, or positive even. It stores the full count because removing one edit from a group of size one or three produces different reports even though both groups previously reported odd. There are q counters and one parity address per two sites. The Python implementation uses a byte per parity.

Only groups reporting nonzero can contain changes. Request all parities incident to those groups. View each candidate site as an edge between a group and a parity address. An edge indicates a change exactly when it contributes one to the parity at each end. An address with only one candidate edge determines that edge. Remove it and subtract its contribution at the other end, repeating until no leaves remain. The decoder checks the original nonzero reports too.

The graph before subdivision is simple and bipartite, so cycles require at least four groups. Three or fewer active groups always give a forest, and their incident address count is at most 3 floor(q/3). Thus all candidate edges are determined. On cycles, reversing a directed cycle of changes can yield identical observations. Rejecting every cycle is conservative. Storage counts are logical records and the two-read-batch bound assumes parallel access to those records.
