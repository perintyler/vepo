# Can a finite source budget certify binary continuations?

```lean
import LongTransfer
open Envelope Envelope.HistoryLong
#eval enough 2 2 1 [[0,1]] [[0,1]]
#eval enough 2 2 2 [[0,1]] [[0,1]]
#check hidden
#check law
#check decision
#check existence
#check gap
```

The answers are true and false. The arguments are the exposed cap, source and target parent limits and their respective policy lists. The Boolean decides whether some finite budget on total fresh vertices in source tests can force agreement on every target continuation. The target fresh count is unrestricted. See [fresh budgets](HISTORYHORIZON.md) for the full definitions.

* For target parent limits zero and one, a finite source list's maximum width suffices whenever ordinary transfer holds.
* At target parent limit two or above, with a length bound on source patterns, the only successes are an old cap below two or a target without any mixed pattern.
* For listed source policies, any successful finite budget can be replaced by the maximum source width. This need not be the smallest such budget.

## Why the binary case changes the answer

Fix any fresh budget d and source length bound B. Compare two unit row histories on exposed labels 0 and 1. Both have self costs zero. The only other entry is 0 to 1, at cost B times d plus one on one side and one more on the other. Every path to another candidate is short. Any cost sum changed by the long route is too expensive to beat a common rival. If there is no rival, both sides agree on whether 1 can win. Thus all source ID observations agree, even for unrestricted parent lists within the fresh budget.

The pair [0,1] has different old optimum costs. The unrestricted binary theorem exposes the difference from any mixed target. The counterexample pair depends on d. Longer input words can defeat this particular pair.

## Replay

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryLong.decision
python3.13 -B research/lean/historylong_controls.py
```

Lean proves these statements for the abstract bounded unit rows. Independent finite graph controls use an old chain with one edge deletion and a detour. They include actual hidden intermediate vertices. Rank inputs come from a disposable fixture.
