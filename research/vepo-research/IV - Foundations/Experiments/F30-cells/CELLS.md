# Pending tasks with a fixed feedback budget

Both ends must agree on a stable task order and the three integer parameters.
For example, pin a Delta and index a sorted list of checks. After the first
wave record every index still needing an attempt. Retries must be safe.
A missing observation should stay pending. The caller handles overflow.

```python
from cells import Cells

sender = Cells(tasks=8, pending_cap=2, decoded_cap=4)
receiver = Cells(8, 2, 4)
bits = sender.encode([1, 6])
assert bits == "011"
assert receiver.decode(bits) == {0, 1, 6, 7}
assert sender.width == 3
```

The payload describes a superset, so extra attempts may consume worker
capacity. An empty pending list can still decode to work. If all tasks
fit the decoded cap, the empty string selects every task. Values are
logical bits represented as a Python string. Metadata, observation cost,
wire framing, error detection and trust are outside this model.

For h tasks, at most k pending and at most t decoded, write t = q k + r
with 0 ≤ r < k. Use m = ceil((h − r)/q) balanced consecutive cells, placing
larger cells first. Any k cells contain at most t tasks. Indeed either all
have size at most q, or there are at most r cells of size q + 1 and all
others have size q. Fewer cells cannot work in this scheme. The kth largest
cell must have size at most q, so all cells together contain at most
t + (m − k)q tasks.

Mark the occupied cells, pad to k, and rank in colexicographic order.
The fixed width is ceil(log₂ binom(m,k)), never above exact padded rank.
For k ≥ 2 the excess over the best unrestricted fixed width is at most
ceil(log₂ binom(2k − 1,k)). At k = 1 it is zero. The bound can still
matter. With 10,000 tasks and k = 100 the width drops from 802 to 703
when t moves from 199 to 200. Avoid inferring comparable changes in the
information required by other protocols.

Encoding needs a scan of the input and sorting at most k indices. Decoding
uses O(k log(m+1)) binomial evaluations plus output expansion. Both use
arbitrary precision integers. No covering tables or task-universe scan
are needed for sparse outputs. See FEEDBACK.md for the block alternative.
