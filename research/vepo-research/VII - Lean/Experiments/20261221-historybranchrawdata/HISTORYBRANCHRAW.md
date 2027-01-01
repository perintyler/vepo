# When does repetition change the raw winner?

```lean
import BranchThreshold
open Envelope Envelope.HistoryBranchRaw
#eval losses (fun i : Fin 2 => i.val == 0) [2,3,5,5]
#check HistoryBranchRaw.race
#check HistoryBranchRaw.flat
#check HistoryBranchRaw.balance
#check HistoryBranchRaw.antitone
#check HistoryBranchRaw.law
```

Use HISTORYBRANCHCLASS.md's fixed two-site extension, with positive bits denoting missing shortcuts. A raw word counts every occurrence of an ID. An active word contains the tip and a leaf and omits the root. Only the hub and root can win. For such a word let L count all occurrences of

- the old hub
- the first appended site
- any leaf lacking a shortcut.

The root wins if and only if L is strictly smaller than the number of tip occurrences. Otherwise the hub wins, including ties. The example has L = 1 and two tips, giving the root. Removing a tip changes the winner.

Every other supported word has an answer independent of the shortcut pattern. There is no winner below length two. At length two or more, a listed root forces root victory. A word without a leaf cannot use any shortcut. Without the tip, unary preservation applies.

For a fixed query, compare its complete raw answer across patterns. Equality of these answers is equivalent to agreement on the strict test, assigned false on inactive words. The test is antitone in the set of missing shortcuts. The false value for inactive words encodes constancy. It does not identify the hub as their winner.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchRaw.law
python3.13 -B research/lean/historybranchraw_controls.py
```
