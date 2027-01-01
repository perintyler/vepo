# Planning disclosure of audit batches

`visibility.schedule` chooses when proposal authors may see earlier audit masks. Each request (source, recipient) earns its positive integer value if the source is in a strictly earlier wave. For up to twelve sites the planner maximizes total value subject to the wave cap. It rejects searches over 100,000 subset transitions. This models opportunities to use prior decisions, with no duration or resource model.

```python
from visibility import schedule, execute

sites = ["engine", "parser", "ui"]
values = {("engine", "parser"): 4, ("parser", "ui"): 3, ("ui", "engine"): 1}
order = schedule(sites, values, waves=3)
assert order.value == 7
assert order.waves == (("engine",), ("parser",), ("ui",))

# A small in-memory demonstration. Replace the IDs with real saved revisions
# and omit inspect to use Vepo's syntax check from the Slot.
ids = dict(zip(sites, ("a"*64, "b"*64, "c"*64)))
panel = ("a.py", "b.py", "c.py", "d.py")

def bind(site, earlier):
    return ids[site]

def inspect(delta, batch):
    return {path: path == "c.py" for path in batch}

answers = execute(order, panel, bind, inspect)
assert all(r.faults == {"c.py"} and not r.unchecked for _, r in answers.values())
```

## Callback boundaries

Use only schedules returned by the planner. Each site binds once to a full immutable Delta ID. The second argument to `bind` maps permitted sources to their opening path tuples. A wave finishes binding every revision before any site in that wave draws its private mask. Execution is serial and the scheduler calls the provided functions in process. It does not isolate untrusted code, enforce access controls or launch agents.

The built-in adapter checks named syntax diagnostics for ordinary nonexecutable Python files in the current Vepo repository. It validates target, names, language, status, modes and diagnostic structure with the portfolio decoder. A clean parse makes no claim about correctness. A custom `inspect(delta, batch)` must give an ordinary dictionary with a stable Boolean for every requested name. A true value indicates a fault. Every subset used must be legal. Errors propagate. Do not retry selectively, condition on availability or count an aborted audit as a success.

## Risk and visibility

Supply a common panel of n distinct paths, even n ≥ 4. By default every site checks the full panel. A partial audit is enabled only if the exact integer or Fraction error cap is at least p = n/(2(n−1)). This scheduler uses two modes and makes no work-optimality claim at intermediate caps. Use `audit.plan` for a standalone unrestricted audit.

Partial mode excludes one common uniform path from all first batches. Each site independently samples half the panel from the rest. Stop on exactly one hit, otherwise read the complementary paths. Unchecked paths remain explicit. No unchecked path has a verification receipt. This research option is unsuitable for mandatory gates.

* With at most one fault per site the diagnosis is exact. For every preselected group of s sites the probability that **all** err is at most p to the power s. The contract is about fixed sites. Selecting failed sites after inspecting results invalidates it.
* Given the excluded path and all earlier results, a site has fresh randomness. For a larger input with r faults outside the excluded path, the chance of exactly one hit is r C(n−1−r,n/2−1)/C(n−1,n/2). This peaks at p for r equal to one or two. Repeated conditioning proves the group guarantee even with adaptive earlier disclosures.
* `draw` defaults to fresh private draws. Custom draws must be independent uniform integers in the requested half-open ranges. Test streams have no probabilistic guarantee. Keep local draws hidden from the proposal they inspect. Even a cycle of two authors who see each other's masks before fixing their own proposals can invalidate the product bound.
* Opening overlap counts aligned names. It does not authorize reusing parse labels across different saved revisions. Marginal equal work on singleton inputs assumes their identities are fixed before selection of the common exclusion.
