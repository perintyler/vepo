# Planning two rounds of prefix checks

Use `interleaving.py` for a merge of known chains. Each named action occurs once, in its chain's order. Every window of `span` actions in the hidden order must contain at least one action of each chain. A probe gives the number taken from each chain. A passing set is exactly an initial segment of the hidden order. A failure names an earlier omitted label and a later included label, in that order, no more than `span` ranks apart. Replies may choose any valid explanation.

```python
from interleaving import Chains, TwoChains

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

audit = TwoChains(chains, 3).recover(first, lambda batch: tuple(map(explain, batch)))
assert audit.word == word
assert audit.pool.missing == result.pool.missing
assert set(audit.pool.possible) == set(result.pool.support)
```

The first batch can be any tuple of distinct count vectors. Sampling uses a seed and uniform choice without replacement over all vectors except the empty and full cuts. The callback receives a tuple of vectors and returns a tuple of replies in order. A pass is `None`. Run these checks independently within each batch. No command is executed by this module.

For existing evidence use `model.analyze(tuple_of_rows)`, with rows `(counts, reply)`. The dynamic program counts interleavings consistent with all replies. After each action it records the next deadlines on that chain and on the successors named by failure explanations. It rejects a chain completed too early for the final window. It tightens deadlines using the number of mandatory successors and propagates deadlines backward along dependencies. States with the same counts and resulting deadlines share one set of continuations. Forward and backward path counts give the number of possible words supporting each interior vector. They count words once regardless of how many explanations would work. They imply probabilities only under a uniform law on the remaining words.

The second batch asks every possible unseen interior vector from `pool.missing`. This guarantees a positive witness at every rank and lets the planner check all recorded answers against the recovered word. `result.sizes` lists callback sizes. The retained pool describes uncertainty immediately after the first batch. Its size can vary with the choice of explanations. The seeded sampler makes no worst-case guarantee about the second batch.

The counting planner `Chains` accepts 2–8 nonempty chains and at most 48 labels. It stops at 60000 attempted transitions per analysis. Both `budget` for total probes and `width` per batch default to 20000 and cannot exceed that limit. Limits are checked before each callback, so a later error may follow real first-round work. Invalid evidence, impossible orders or exceeded limits raise ValueError. The procedure assumes a fixed hidden interleaving. It does not certify process isolation or invariance of real software under reordered execution.

## Two chains without counting orders

Use `TwoChains(chains, span)` for exactly two chains totaling up to 128 actions. Sampling, evidence, probe limits and recovery work the same way. Its `analyze` returns a `Domain`. The `possible` tuple lists every feasible interior prefix in rank order, `missing` removes observed passes, and `edges` counts distinct directed implication edges. This planner gives no multiplicities. Each missing probe is necessary if the final batch must obtain a pass for every rank for any compatible order. Recovering the order by inference alone can be cheaper.

Each Boolean variable records which of two actions on opposite chains came first. Monotone rows and columns encode the chain orders. At rank `t`, having seen at least `i` actions from A is equivalent to A's action `i` coming before B's action `t + 1 - i`, using one-based indices and constants at the boundaries. A distance limit implies that whenever the earlier action has occurred by rank `t`, the later one has occurred by `t + span`. These constraints yield an implication graph with at most 8,194 vertices. The planner stores reachability bitsets on its strongly connected components.

An exact count `i` requires threshold `i` to hold and threshold `i+1` to fail. If each requirement is possible separately, the count fails exactly when the thresholds force each other. For example, take two length-four chains and span five. Query (0,4) and (4,0) and receive A1 before B4 and B1 before A4. At rank two, both (0,2) and (2,0) remain possible. The intermediate (1,1) would make both final actions due by rank seven, which is impossible.
