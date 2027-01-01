# Check a sample using one-slot budgets

```lean
import ViewProbesCases
open Cache Cache.ViewProbes
#check ViewProbes.tinyLaw
#check ViewProbes.compareLaw
#check ViewProbes.universal
#check ViewProbes.transfer
#eval outcomes [0,1] id destCode
#eval outcomes [0,1,2,3] sourceCode destCode
#eval ViewProbes.compare [0] [0] permit id id
#eval ViewProbes.compare [0] [0,1] permit id id
```

Take a reference catalog already known to give correct answers for every budget, using the same source and destination keys and hit permission predicate. A complete catalog suffices. HISTORYVIEWSAMPLE.md describes the more general requirement.

Count the distinct permitted source keys in the reference. If there are r > 0, schedule r + 2 source and destination budget pairs. Each cache has one entry and one byte. All weights are one or two, so a weight of two excludes a key.

* Admit every key on both sides. This exposes a missed merge when more than one target key can be demanded.
* Admit just the first eligible source key on the source side and every destination key. This catches a missed split.
* For each eligible source key, admit just that one at source and exclude all destination keys. These tests expose missing source representatives.

Compare the two catalogs on whether the checker returns a failure. Agreement on the suite is equivalent to the candidate being correct at all budgets, even when some limits or weights are zero. No tests are needed for zero eligible source keys. The count describes scheduled pairs. Each pair invokes scans, and comparison can stop early.

Each of the four tests in the two-key example has an omission counterexample. No general optimality claim about the number of tests is needed. The last two evaluations illustrate a false pass when the candidate and reference have the same omission. Projected ID checks use modeled graph answers.

```sh
python3.13 -B research/lean/library.py check Cache.ViewProbes.twoOmissions
python3.13 -B research/lean/historyviewprobes_controls.py
```
