# Choose a batch by the information it reveals

The planner accepts a small table of possible states, positive integer prior weights, and one deterministic job outcome per state. Jobs have unit cost and can have any nonnegative integer outcomes. Give a target column to maximize information about a specific label. By default every state has a different label. A wave is a batch chosen before any of its replies arrive.

Run from research/foundations with Python 3.13.

```python
from information import optimize

# States are clean, issue in the first file, issue in the second.
jobs = {"first": (0, 1, 0), "second": (0, 0, 1), "either": (0, 1, 1)}
plan = optimize([6, 1, 1], jobs, budget=2, waves=2)
assert plan.batch == ("either",)
assert plan.expected_jobs == 5 / 4
print(plan.information_bits)
assert plan.follow([0]).states == (0,)
step = plan.follow([1])
assert step.batch == ("first",)
assert step.follow([0]).states == (2,)
```

Read the jobs in `batch` and pass the outcomes in that order to `follow`. Empty batches are leaves. The `states` tuple indexes hypotheses still possible. A reply absent from the table raises ValueError. A reply matching a modeled state can still come from an unmodeled state. For example, the two-file illustration omits simultaneous issues. Inferring a clean file requires that exclusion to be independently justified.

The planner minimizes remaining target entropy, then expected jobs, with a hard cap on jobs and waves along every path. If target masses in a leaf are c and sum to w, its score is w to the w divided by the product of c to the c over positive classes. Multiplying the scores over leaves compares conditional entropies exactly for the given integer masses. The displayed bits use floating point. `expected_jobs` is exact. An apparently uninformative first job may enable a later informative choice. Only constant replies can always be skipped on that basis.

The full table is fixed across waves. Timeouts, changed job availability and noisy reports require separate modeling. No repository action is executed. Search is exponential and explicitly limited to 24 jobs, total prior weight 4096 and 100000 candidate batches per call. Exceeding the batch limit raises RuntimeError without returning a partial plan.
