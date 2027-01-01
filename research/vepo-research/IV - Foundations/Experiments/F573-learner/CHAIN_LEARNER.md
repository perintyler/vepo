# Learning which chain sites to inspect first

A change on A at index i and one on B at j ≤ i block reuse. Each log
records a completed check of this condition on one immutable tape. Use
`chain_learner` to choose the first batch for future checks. Every allowed
choice works on arbitrary bits within two batches and n + ceil(n/3)
observations, for chain length n ≥ 5. Training affects the expected cost.

```python
from chain_learner import inspect, learn, loggers, verify

def check(opening, a, b):
    def probe(batch):
        return tuple(bool((a if s == "A" else b) >> i & 1) for s, i in batch)
    return inspect(opening, probe, budget=11)

# Replay a small balanced training set for each logging policy.
logs = [check(f, a, b) for f in loggers(8)
        for a in (3, 28, 224) for b in (3, 28, 224)]
fit = learn(8, logs, max_scores=63)
cut, witness = verify(check(fit.opening, 2, 32))
assert cut is not None and witness is None
```

Use integer masks with bit i for position i, starting at zero. Each probe
must return a tuple of booleans in request order. Bind the site order,
source versions and replies to a stable snapshot in the caller. Verification
checks mask structure and observed evidence. It cannot authenticate replies.
A cut k certifies B clear below k and A clear from k onward. A witness
gives observed A and B indices in that order.

## Collecting logs

Use every opening in `loggers(n)`. In live use, cycle them before seeing
the input. Train on comparable workloads and retain early successes too.
Each candidate is priced against the first logging policy whose first
batch it contains. Missing bits cannot affect this calculation. After the
logging opening, every variable still able to change the verdict was read.
Fixing additional variables can only shrink that set. The recorded marks
therefore suffice to compute the competing reader's cost.

The learner compares exact means and breaks ties by A mask then B mask.
The reported mean is a training estimate. Measure performance on fresh
inputs. Unbalanced groups, workload drift or assignments correlated with
the changes can bias the comparison.

For q = ceil(n/3) and s = 3q − n, the s + 1 logging policies cover
1, 2q + 1 or (2q + 2)(2q + 1)/2 candidates for s = 0, 1 or 2.
For equal groups with m records apiece, allow m times the candidate
count in `max_scores`. The limit counts candidate-record comparisons
after log validation. A call raises if a group is missing, a record is
malformed or the requested comparison count exceeds the allowance.
