# Maximum batch of guaranteed distinct traces

Use the same oracle promise as [the pair planner](SAFE_PAIR.md). On a single unobserved frontier the final length is fixed, optional masks restrict byte values, arbitrary unary byte tests are possible, and there are at least k reachable leaves. A returned batch is largest among those whose probes must all reach distinct leaves under every such tree.

```python
from safe_batch import capacity, maximum_batch

assert capacity(7, 4) == 3
texts = [b"110000", b"001100", b"000011",
         b"100000", b"001000", b"000010", b"000000"]
batch = maximum_batch([texts], 6, 4)
assert len(batch) == 3 and all(texts[p.choices[0]] == p.text for p in batch)
```

Let m be the number of distinct feasible texts. For k≥2 every pair must include at least r=m−k+2 texts in its coordinatewise box. That is, each of those texts uses one of the pair's two bytes at every position. This is exactly the pair condition. For b selected probes, a sharp necessary inequality is

    m ≥ b floor(r/2) + (r mod 2).

The function capacity returns the largest possible b across all languages with these counts and unrestricted length. Individual languages can do worse. When k=1 only one probe is guaranteed.

For three probes, the intersection of all three boxes has at most one text since each coordinate would need a majority value. Each pair misses at most k−2 texts, so a triple is impossible above 3k−5 texts. The algorithm therefore uses safe_pair and caps distinct suffix enumeration at 3k−4. Only smaller cases need exact maximum clique search. The resulting time is polynomial in the menu input for fixed k, and can be exponential in k. The code should be used with small k. Success only concerns distinct traces. Their value, cost and availability require independent checks.
