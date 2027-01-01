# Sampling agreement across shared inputs

Use signed_probe.py when a fixed panel can be placed in an eight-symbol grid and the random inputs of each trial are declared. It reuses the Trial format from [private inspection](PROVENANCE.md). Here the target is the population average of the squared conditional sign mean. This is a measure of agreement. A consistently wrong panel also scores highly.

```python
from fractions import Fraction
from provenance import Trial
from signed_probe import audit, sample, score, budget

# Synthetic IDs and stable labels for deterministic replay.
jobs = tuple(Trial("a"*64, f"trial{i}.py", (f"block{i//4}",)) for i in range(8))
assert audit(jobs).draws == 3
tickets = iter((0, 0, 1))
result = sample(jobs, draw=lambda n: next(tickets),
                inspect=lambda delta, paths: {p: True for p in paths})
assert len(result.labels) == 2
assert result.score == Fraction(1, 3)
assert score(1, result.selection, dict(result.labels)) == result.score
assert budget(8).draws == 21
```

## Conditions for use

Place trials in row-major order, using the zero-based index written as d base-eight digits with leading zeros. Every source name may touch at most four distinct digits on each axis. A single source can touch many trials. List every shared random input under its own consistent name and include private randomness. Bind each result to a unique immutable revision and literal Python path. Commit to this layout before seeing the replies.

On a random task assume independent source values conditional on task state, with each trial a stable function of its sources. All trials must have the same conditional sign mean x. A true label represents +1 and false represents −1. The checks validate the declaration's shape only. A common path, a new revision, and a passing syntax check cannot establish these statistical conditions.

For real saved targets sample(jobs) checks the complete map, draws uniform tickets with replacement and groups distinct inspections by revision via Vepo syntax. An incomplete named result raises an error. A custom inspect function must provide stable Boolean labels. The draw function must supply independent uniform indices for the guarantees. Store the original ordered map alongside the receipt. A replay verifies arithmetic only.

## Interpreting the receipt

All unordered pairs of draw positions contribute, including repeated indices. Multiply the two labels as signs, negating for every axis on which their digits agree. Average and scale by 4^d/(1+3^d). Values can be negative or exceed one. Average independent task scores without clipping. Under the assumptions the absolute population bias is at most 1/(1+3^d) and the per-task second moment is bounded by the reported value, at most four. Small numbers of tasks can leave substantial noise.

The kernel on one axis is J−2I. On any four symbols its operator norm is two. On eight symbols it is six. Tensoring and dividing by 2^d bounds its norm on any declared source by one and on the entire panel by 3^d. The conditional covariance splits into positive matrices supported on sources by revealing one independent input at a time. Their total trace is 8^d(1−x²). This proves the bias bound after accounting for the normalization of the mean term.

The planner computes draw requirements directly. The saved-target adapter reads the entire declaration, which has 8^d entries. For an implicit layout with its own trusted incidence proof, generate the indicated number of independent draws externally and pass their tuple and distinct Boolean labels to score. That lower-level function checks the arithmetic inputs alone. With u distinct indices, scoring takes O(d u²) digit comparisons plus integer arithmetic. No guarantee on elapsed time is intended.
