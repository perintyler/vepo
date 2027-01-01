# Discover ordered traces in waves

Choose one occurrence per menu conditioned on total length. A fixed observer must choose its next one-byte membership test or stop using only earlier answers. The reply includes every test as (byte offset, bit mask, Boolean decision) and an opaque stable label. Test mask bit b means byte b passes. The callback accepts one tuple of independent probes per wave and returns a reply per probe in the same order.

```python
from frontier import Trace, waves
from random import Random

def observe(probes):
    for p in probes:
        yes = p.text[0] == 97
        yield Trace(((0, 1 << 97, yes),), "starts with a" if yes else "other")

sites = [[b"a", b"ab", b"y"], [b"bc", b"c"]]
run = list(waves(sites, 3, observe, Random(54).randrange, text_limit=100))
assert sum(map(len, run)) == 2
assert {r.probe.text for batch in run for r in batch} == {b"abc", b"ybc"}
```

With text_limit omitted, the sampling unit is a complete occurrence vector. A positive text_limit instead requests uniform distinct texts within each prefix, with one deterministic occurrence witness per text. It limits the number of states constructed by determinization, including the root. Exceeding the limit raises OverflowError before dispatch. Both graphs and transition storage still cost memory. No automatic change of law. Give randrange(N) independent uniform integer draws in [0,N) for the sampling claims. Exact coverage uses only that each rank is valid.

Each wave visits every pending prefix once. For the observed path, compute the earliest disagreement on each arc of the menu graph. A complete path disagrees first at the minimum of its arc scores. An arc scoring r witnesses a feasible first difference there iff both an incoming and an outgoing path exist with all scores at least r. Two graph passes find these by maximizing the minimum. Ignore differences before the pending prefix. Every other trace there belongs to exactly one of the new sibling prefixes. This gives exactly one call per reachable trace, even without knowing the count. Zero feasible choices give zero calls.

Repeated tests, empty alternatives, holes and aliases are allowed. Failed observations must stop the run. Returned evidence is checked against the sampled bytes and previously exposed prefix. These checks cannot establish that the observer obeys the model on unprobed inputs. No source availability, parser purity or native trace promise is inferred. Private randomized wave bounds assume the observer was fixed before sampling. A skewed occurrence distribution can take far more waves than a uniform text distribution.
