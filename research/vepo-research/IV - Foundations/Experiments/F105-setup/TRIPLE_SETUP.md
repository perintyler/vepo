# Setup groups for adaptive syntax audits

In a fixed even panel of at least ten named paths, suppose the first access to any of three related paths incurs shared setup work. The following research sampler can announce the groups before a proposal author chooses a saved Delta. It keeps the identities of actual checks private except for one designated path. This is an optional model for diagnosis, with full coverage as the default.

```python
from fractions import Fraction
from triple_setup import run

paths = tuple(f"module{i}.py" for i in range(10))
def bind(setup):
    # The proposal can use the public partition and the anchor status.
    assert setup.anchor == paths[0]
    return "a" * 64  # illustrative ID for the in-memory callback

def inspect(delta, batch):
    return {path: path == paths[0] for path in batch}

setup, delta, result = run(paths, bind, inspect=inspect,
                           error=Fraction(5, 9), draw=lambda limit: limit - 1)
assert result.faults == {paths[0]}
assert len(result.unchecked) == 5
touched = setup.touched(result.batches[0])
assert len(touched) <= 3
```

For a real run omit `draw` to use fresh independent private draws, return a real full Delta ID, and omit `inspect` for the Vepo syntax adapter. That adapter expects ordinary nonexecutable Python files with literal relative paths in the current repository. It validates receipts using the portfolio decoder. The example fixes draws for reproducibility and carries no random-risk guarantee.

## Sequence of decisions

1. Put the designated path first. The rest are split in order into cells holding `triples` groups of three each (default three groups). Remaining paths are listed in `setup.leftovers`. At least one cell must fit.
2. Unless an exact integer or Fraction error cap of at least n/(2(n−1)) was explicitly supplied, the plan checks all paths. In partial mode it announces whether the first path is included and gives the binder a random partition in every cell.
3. The binder returns a full immutable ID. Only then are cell totals, individual loads and the remaining checked names sampled. The verifier must supply one stable Boolean per name for any requested batch. A true value indicates a fault. Missing labels or unavailable checks must abort.
4. Partial mode stops on a single hit and otherwise checks the complement. `result.unchecked` distinguishes unverified names. `setup.touched` counts groups for the supplied batch only and excludes the anchor and leftovers. No setup savings are assumed for the second batch.

## Why the counts matter

For a cell of 3h names receiving r checks, `profiles(h, r)` returns at most two occupancy histograms with exact rational weights. Each histogram counts the groups receiving zero, one, two and three checks. The sampler minimizes expected groups touched under the requirement that, at each fixed r, every name and pair has its uniform-sample inclusion probability conditional on the public grouping. It preserves those probabilities on the full panel, even after disclosing the first path's status. The higher-order proof in Foundations F104 also bounds the probability of a single hit on any set of at least two faults by n/(2(n−1)). Exact diagnosis holds for zero or one fault. The input may depend on the public setup.

Actual private draws, group loads, hit totals and selected names must remain hidden until binding. Trusted in-process callbacks are assumed. Never retry selectively or translate a partial diagnosis into a complete verification receipt. The shared setup model does not imply a measured speedup, and the adapter does not change Vepo's caching or acceptance behavior.
