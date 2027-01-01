# Two rounds with failure explanations

Use `explanations.py` on the research Python path. As in [BATCHES.md](BATCHES.md), the passing endpoints are A then the checkpoint then B, and B then the checkpoint then A. Name 1–23 actions in each group. For a proposed order, the flip set contains the actions on the opposite side of the checkpoint from their start. The passing flip sets are the prefixes of an unknown alternating word starting with A.

A passing reply is `None`. A failure identifies an earlier missing action and a later included action, in that order. They must be one or three positions apart in the hidden word. The choice can vary between probes. Here is a complete simulated checker.

```python
from explanations import recover, verify

a, b = tuple("abc"), tuple("xyz")
word = "byaxcz"

def explain(order):
    flipped = set(order[:order.index("|")]) ^ set(a)
    for span in (3, 1):
        for x, y in zip(word, word[span:]):
            if x not in flipped and y in flipped:
                return x, y
    return None

def batch(orders):
    return tuple(map(explain, orders))

result = recover(a, b, "|", batch)
assert result.word == tuple(word) and len(result.sizes) <= 2
assert verify("|", result.passed, result.route)
```

The first callback tests all distinct singleton flip sets and complements. Every action except the first and last then has both a known predecessor and a known successor. The second callback covers all remaining prefix sets compatible with those edges and the distance bound. A dynamic program stores the last three labels, checks each incoming arc, and enforces an outgoing deadline on the oldest label. A backward pass keeps only completable states. There are at most 125 states per rank under the promise. Full schedules still require space proportional to their length per probe.

The optional `width` and `budget` parameters cap per-batch and total probes respectively, both defaulting to 6000. The planner checks each batch before calling out. A second-batch rejection can occur after first-batch work has already been spent. Invalid replies, incompatible graphs and exceeded limits raise ValueError. Exceptions raised by the callback propagate. The module does not run builds or attempt retries.

The first two entries of `passed` are the supplied endpoints, assumed truthful. The route contains zero-based adjacent swap indices. The independent `verify` function uses only positive orders to check each changed prefix. A crossing requires a witnessed cut. Within a side, some passing prefix in that same gap must show the new orientation of the swapped pair. This suffices for fixed forbidden membership patterns involving the checkpoint and at most two other actions. It does not verify history-dependent or larger checks, nor establish the checker promise beyond the recorded transcript.
