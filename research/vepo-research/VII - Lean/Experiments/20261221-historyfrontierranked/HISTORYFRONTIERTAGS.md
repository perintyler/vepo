# Reusing shared decisions with failure tags

```lean
import FrontierReuse
open Envelope Envelope.HistoryFrontierTags
#check keyLaw
#check answerLaw
#check HistoryFrontierTags.law
#check reusable
#check cacheLaw
```

Choose a reference history and faithful word tests from HISTORYFRONTIER.md. An operation groups a fixed set of tests. Its status may vary with history. When ready it reports their conjunction, otherwise it returns a refusal with its tag. All ready tests pass at the reference. The joint key records the full status function and the union of groups with true ready answers.

To recognize the reference, require **matching status and unrestricted history substitution**. Distinct statuses already give distinct keys. Among matching statuses, agreement with the reference key means passing every test in any ready group. A failed test prevents every containing group from contributing that test to the union.

## Exact condition for replay

From a finite comparison list keep the histories with matching statuses that fail substitution. Assume just those histories improve the reference in the sense of HISTORYFRONTIER.md. Each minimal such failure must fail an active test. This condition is necessary and sufficient for key equality to recognize the reference. Two different histories that both fail may have equal keys.

Under the capacity assumptions in Cache.lean and Joint.lean, the same condition is equivalent to replaying all valid finite cold-start plans with the encoded entries. Destination slot and byte limits are at least the source limits and each encoded item weighs at most its original. The plan preserves acquisition errors, selected hit flags, all original tagged answers and the reference recognition answer. A single bypassed acquisition witnesses the reverse direction. Ordinary tagged answers alone decode independently of coverage.

This is existence of a plan with optional bypass. For an automatic policy with one byte available, two accesses to the same two-byte item can both miss. Shrink it to one byte and the second can hit. The model does not imply equal policy behavior or native speedups.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryFrontierTags.cacheLaw
python3.13 -B research/lean/historyfrontiertags_controls.py
```

The fixture uses actual ranked parents and three synthetic alternatives. Failure schedules, queries and cache events are modeled.
