# Communicating pending investigations

Use when independent workers draw task IDs from the same list. The sender knows which tasks were attempted. The receiver needs a small list guaranteed to contain every unattempted task. Additional entries let an agent repeat earlier work. A member of the decoded set may already have been attempted.

```python
from feedback import Feedback

sender = Feedback(tasks=6, pending_cap=2, decoded_cap=3, block=2)
receiver = Feedback(6, 2, 3, 2)
message = sender.encode({2, 4})
pool = receiver.decode(message)
assert {2, 4} <= pool and len(pool) <= 3
print(message, sorted(pool))
```

Both sides must agree on all parameters and the ordering of task identities before dispatch. IDs start at zero. Each sender with at most pending_cap pending IDs can send a binary string. Overflow raises ValueError. A caller using a probabilistic budget must define its own overflow signal. The string has variable length and carries no authentication or task identity metadata. Count actual bits and include any framing. Short inputs often cost more than an exact list.

Compress consecutive IDs into equal cells with a possibly shorter final cell. Mark cells with pending work. Pad the marked set to pending_cap and divide into intervals, splitting dense intervals further at the block limit. A block containing k marks gets the floor of k times the ratio of the decoded cell cap to the padded count. The sum of those floors respects the total cap, even after expanding all cells to tasks. Empty blocks send no membership payload.

Small blocks use a deterministic greedy family of supersets. Within a block the optional max_work limit bounds a conservative estimate of subset comparisons per new greedy table. Above it use exact combinatorial ranking of marked cells. Both sides must use the same setting. Zero forces ranking whenever the result is not trivial. None removes this limit and is suitable only for very small tables. The cap does not bound bit complexity, total memory, the number of tables or scans. The research code returns a Python string and caches generated tables in memory.

This is a planning primitive. It does not launch agents or modify a Delta. It cannot certify a verification result or provide evidence of a missing provider.
