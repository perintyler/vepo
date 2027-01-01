# Checking new hit sources

```lean
import ViewIndexCases
open Cache Cache.ViewIndex
#eval results 1
#eval results 2
#check ViewIndex.factor
#check ViewIndex.witness
#check ViewIndex.shallow
```

Use HISTORYCOLDRESET.md with a finite old corpus. Store the initial observations and the targets of all old transitions. Every cut is either an initial cut or follows some event. This includes the empty trace. Membership in this list implements the reset test, with no need for decidable equality of the original input keys.

At positive preview depth, check the old policy problem and check membership of every added hit source. The two checks together decide whether the extension has a policy, assuming the fallback label names an old start. On success the policy compiled for the old corpus works unchanged.

The evaluations show old feasibility, source membership, their conjunction and direct compilation. The old trace acquires 0 and then hits it. The added trace appends a non-hit acquisition. At depth 1 all four checks pass. At depth 2 only the first passes. The preview at the hit includes the added event, so the source is unseen. This happens even when the original labels use just elapsed length, because reset tests the view before applying the label map.

At depth zero, a hit can follow an old prefix without being visible at that cut. See HISTORYVIEWLOOPS.md for an exact test.

```sh
python3.13 -B research/lean/library.py check Cache.ViewIndex.loses
python3.13 -B research/lean/historyviewindex_controls.py
```
