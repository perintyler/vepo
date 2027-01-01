# Splitting a sequence at verified resets

`streaks.py` counts consecutive syntax faults ending at each target of an ordered Vepo panel. A clean target has count zero. A faulty one has count one more than its predecessor, with initial count zero. This can track fault persistence along a supplied sequence of saved versions. The caller determines the order. Nothing infers a parent relation from IDs.

A clean target clears the entire state for its successor. It can therefore certify an independent restart of this computation. Syntax alone cannot establish the absence of other software dependencies.

## Example

Run with Python 3.13 in `research/foundations`. The example uses a synthetic adapter.

```python
from reads import Source
from streaks import run, replay

panel = tuple(Source("a"*64, f"item_{i}.py") for i in range(1, 10))
clean = {"item_3.py", "item_6.py"}

def inspect(delta, paths):
    return {path: path not in clean for path in paths}

result = run(panel, deadline=3, budget=2, rounds=1, inspect=inspect)
assert result.split.cuts == (3, 6)
assert result.waves == ((0, 3, 6), (1, 4, 7), (2, 5, 8))
assert result.streaks == (1, 2, 0, 1, 2, 0, 1, 2, 3)
verified = replay(panel, 3, result.split, inspect=inspect)
assert verified.streaks == result.streaks
```

For real targets run from the Slot root with `PYTHONPATH="$PWD/research/foundations"`, supplying full immutable IDs and ordinary nonexecutable Python paths. Omit the adapter to use Vepo syntax. A custom adapter must return a stable named Boolean per requested file in the given revision. True means a syntax fault. Every observation belongs to one revision and path. Missing, malformed or unavailable observations abort the calculation.

## Contract

* The deadline counts logical job waves after planning. The budget counts distinct targets read in advance. Rounds cap the number of advance batches, including the repair batch. A batch can use multiple CLI calls, grouped by ID and up to 64 files at a time. Execution records independent jobs by wave and issues requests synchronously. No elapsed-time speedup is promised.
* Probe and worker waves use zero-based job indices. A cut is the **count** of jobs before the restart. At cut c the job with index c−1 must have a clean receipt. The successor has index c and starts at zero state. The final job needs no such receipt. Each target is inspected once within a call, using cached labels from earlier waves of that call.
* `run` returns a split only when the clean labels support the entire deadline. Otherwise it returns `split=None` and still computes the complete sequence serially. A bounded search can miss an existing split. `replay` verifies a supplied split against the expected ordered panel and deadline, re-reads its cuts and refuses an invalid split before issuing job waves. Only pass a split object as data, never deserialize untrusted executable objects.
* The panel must be a tuple of 1 to 16384 distinct targets. The deadline ranges from one to the panel size. The advance budget ranges from zero through one less than the size. Use 1 to 32 rounds. All counts are integers.

## Why the planner works

For fixed verified labels, take the farthest known clean cut within the next deadline whenever the tail is too long. By induction this reaches at least as far as any other choice with the same number of cuts. If it cannot advance, no valid schedule exists on those observations. Jobs at equal offsets in the selected segments can be grouped into one wave. Induction from the verified zero states gives exactly the serial streaks.

The advance policy chooses a regular grid with windows narrow enough to fit one probe per window when the budget can possibly suffice. If every window has a clean cut, the largest possible gap including the endpoints is at most the deadline. For an unresolved window, the repair considers the full interval including both neighboring windows or up to a boundary. Thus a full advance budget finds a split whenever one exists. A smaller budget can end the search sooner.

The size heuristic comes from minimizing expected work to find one zero among fresh fair bits. With penalty y for an unresolved window and one more wave available, a simultaneous probes cost a + y·2^(−a) in expectation. For y ≥ 2 choose floor(log₂ y). Starting at four times the deadline as the repair penalty, the planner iterates this calculation backwards using exact rationals. Windows, overlap and caps can change the optimum. The fair independent model motivates the heuristic only. Safety and equality with serial evaluation hold for every stable Boolean sequence.
