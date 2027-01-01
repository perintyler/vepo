# Planning two rounds of prefix checks

Use `interleaving.py` for a merge of known chains. Each named action occurs once, in its chain's order. Every window of `span` actions in the hidden order must contain at least one action of each chain. A probe gives the number taken from each chain. A passing set is exactly an initial segment of the hidden order. A failure names an earlier omitted label and a later included label, in that order, no more than `span` ranks apart. Replies may choose any valid explanation.

```python
from interleaving import Chains

chains = (("a", "b", "c"), ("x", "y", "z"))
model = Chains(chains, 3)
word = tuple("axbycz")

def explain(counts):
    chosen = set(chains[0][:counts[0]] + chains[1][:counts[1]])
    for x, y in zip(word, word[1:]):
        if x not in chosen and y in chosen:
            return x, y
    return None

first = model.sample(4, seed=277)
result = model.recover(first, lambda batch: tuple(map(explain, batch)))
assert result.word == word
assert model.analyze(result.evidence).words == 1
assert sum(result.pool.support.values()) == 5 * result.pool.words
```

The first batch can be any tuple of distinct count vectors. Sampling uses a seed and uniform choice without replacement over all vectors except the empty and full cuts. The callback receives a tuple of vectors and returns a tuple of replies in order. A pass is `None`. Run these checks independently within each batch. No command is executed by this module.

For existing evidence use `model.analyze(tuple_of_rows)`, with rows `(counts, reply)`. The dynamic program counts interleavings consistent with all replies. After each action it records the next deadlines on that chain and on the successors named by failure explanations. It rejects a chain completed too early for the final window. It tightens deadlines using the number of mandatory successors and propagates deadlines backward along dependencies. States with the same counts and resulting deadlines share one set of continuations. Forward and backward path counts give the number of possible words supporting each interior vector. They count words once regardless of how many explanations would work. They imply probabilities only under a uniform law on the remaining words.

The second batch asks every possible unseen interior vector from `pool.missing`. This guarantees a positive witness at every rank and lets the planner check all recorded answers against the recovered word. `result.sizes` lists callback sizes. The retained pool describes uncertainty immediately after the first batch. Its size can vary with the choice of explanations. The seeded sampler makes no worst-case guarantee about the second batch.

The implementation accepts 2–8 nonempty chains and at most 48 labels. It stops at 60000 attempted transitions per analysis. Both `budget` for total probes and `width` per batch default to 20000 and cannot exceed that limit. Limits are checked before each callback, so a later error may follow real first-round work. Invalid evidence, impossible orders or exceeded limits raise ValueError. The procedure assumes a fixed hidden interleaving. It does not certify process isolation or invariance of real software under reordered execution.
