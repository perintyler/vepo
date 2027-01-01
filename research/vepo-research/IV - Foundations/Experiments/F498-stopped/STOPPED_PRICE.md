# Evaluating a different rule after early stopping

Use `research/foundations` on PYTHONPATH. The logger is the rule that actually collected calibration data. The target is the rule whose price you want to estimate. Only their longest reachable lengths constrain the comparison. The target must fit the logger's maximum, even if the logger often stops earlier.

```python
from fractions import Fraction as F
from forecast_plan import forecast
from stopped_price import stopped_price

logger = forecast(F(1, 2), F(3, 4), 64, 16, batches=2, width=3)
# A one-vote target pays 1 for the vote plus 40 on average if wrong.
table = stopped_price(logger, (41, 1), labeled=True)
assert dict(table.scores)[4, 4] == -11
hist = {(1, 0): 64000, (1, 1): 192000,
        (4, 0): 1000, (4, 1): 12000, (4, 2): 54000, (4, 3): 108000, (4, 4): 81000}
interval = table.bound(hist)
assert interval.lower <= 11 <= interval.upper
assert interval.compare(8) == "decline"
```

The synthetic counts represent accuracy 3/4. For a general target supply the table returned by `panel_price.cost_curve`. Each index gives expected cost conditional on the total number of correct replies in a hypothetical complete run, including ignored padding. The actual log contains only the replies requested. Each histogram key is (actual length, number correct) with labels and (actual length, number affirmative) without labels. The value is a count of tasks. Omit zero counts. Include all tasks, even the ones that ended early. For logs with complete fixed panels use `panel_price.certify`.

## Statistical contract

Use independent calibration tasks with equal truth probabilities. Task accuracy in [1/2, 1] varies independently of truth. Given truth and accuracy, replies must be independent with the same symmetric accuracy. The logger must be the same known deterministic policy throughout. Labels, if used, must be available for every task. A target can use different priors or prices if its accuracy distribution is unchanged. Model violations can lead to misleading intervals, even if no validation error occurs.

With labels, a real score on each record reproduces the expected target price for every accuracy. Scores can be negative. Without labels only the symmetric part of the polynomial is estimated. A deterministic bound on the remaining part is added to the interval. The resulting interval can be wide. A maximum-length path that almost never occurs can make the estimate unstable.

## Calculation

The algorithm counts all ordered paths to each record. Conditional on total correct in a padded sequence, all positions of correct replies are equally likely. These probabilities form a matrix mapping record scores to conditional costs. For unverified logs the matrix has identical reflected rows. Keep one row from each pair.

Among scores solving this linear system, the algorithm minimizes the second moment for accuracy 1/2 by solving the weighted normal equations in exact fractions. This criterion need not minimize either variance at other accuracies or interval length. For every score table the observed mean is corrected using the empirical CDF bound from PANEL_PRICE.md in lexicographic record order. The coverage is at least 95% simultaneously for all target rules on the same logger and record convention. Inconsistent bounds raise an error. This offline implementation accepts at most 16 replies per path and takes no external action.
