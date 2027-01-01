# Checking whether known prefixes can coexist

Use `interpolate` when each chain has a known internal order and a passing check reveals the number of completed actions on each chain. The hidden order must touch every chain in each window of `span` consecutive actions. This API takes positive observations only. Use `interleaving.py` for evidence that includes short failure explanations.

```python
from interpolation import interpolate

lengths = (2, 2, 2)
left, right = (0, 1, 1), (2, 1, 1)
order = interpolate(lengths, 3, (left,)).word
assert order == (1, 2, 0, 1, 2, 0)
assert interpolate(lengths, 3, (right,)).word is not None
result = interpolate(lengths, 3, (right, left))
assert result.word is None and result.conflict == (left, right)
```

A word lists zero-based chain indices. Take the next action from each indicated chain. It is one compatible order and can differ from the actual order. A conflict is a pair of observations, possibly including an implicit endpoint. The empty prefix and the final vector are always assumed. Repeated identical observations are harmless.

## How to check a conflict

Subtract the earlier vector from the later one. Divide the difference in ranks by the effective span to get quotient `q` and remainder `r`. Each chain must contribute at least `q` actions in the full windows. At most `span - r` chains can contribute exactly `q`, since all such chains are absent from the remaining tail and that tail fits in a full window. In the example, the two ranks are two actions apart. Both actions would have to come from chain zero, leaving just one place for the two other chains in a three-action window.

These pair conditions also suffice. To insert one next action, each earlier interval tight on the missing-chain bound requires a chain absent from its final partial window. Those sets are nested by tail length. Each later observation excludes any chain that would fall below its full-window minimum after taking the action. As later observations are processed in order, only a new smallest positive remainder can add exclusions. The number added is bounded by the decrease in remainder, by applying the pair conditions between the two later observations. Inside the smallest tight set of size `h`, a future remainder `r` excludes at most `max(0, h-r)` members by the pair conditions across both intervals. Thus at least one choice survives. If there is no tight set, subtract the quotient from every increment at the first positive future remainder. A residual count of at least two survives all subsequent exclusions. Otherwise the residuals are binary with sum at least the remainder, so the same decrease bound leaves a choice. If there are no positive future remainders, no chain is excluded.

## Construction and limits

In slot `s`, after `k` actions of chain `i`, the next action is eligible when

    s >= 1 + span*k + max(u - span*count_i(u) for observed u >= s).

This is the future full-window minimum rearranged. The oldest eligible chain satisfies every tight past constraint. The scheduler computes the maxima in reverse order and maintains two heaps for pending and eligible actions. For `m` chains, `N` actions and `h` observations including endpoints, a successful run uses O(mh + N log(m+1)) time and O(mh + N) space. On rejection a binary search for the earliest incompatible collection can add a factor O(log(h+1)) to time.

Use tuples of positive integer lengths and nonnegative integer count vectors in any observation order. The span must be an integer at least the chain count and is clipped to `N`. The implementation allows 100000 actions and 500000 observed counts including endpoints and duplicates. Malformed or oversized inputs raise ValueError. No code from the represented actions is run.
