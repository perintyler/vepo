# Grouping the answers to reduced pair queries

```lean
import PoolCache
open Envelope Envelope.HistoryBranchPool
def target : Pattern 4 := fun i => i.val==2
#eval (menu target).map (fun g => HistoryGroupPanel.pack g)
#check HistoryBranchPool.singleChanges
#check HistoryBranchPool.minimum
#check HistoryBranchPool.cardinal
#check HistoryBranchPool.checked
```

For the two-site extension of HISTORYBRANCHREDUCED.md each leaf pair reveals one shortcut bit. A group returns true when none of its selected pairs yields the root. This counts grouped verdicts. Evaluating one can require many pair queries.

To recognize a fixed pattern among every alternative, it suffices to distinguish all one-bit flips. For each coordinate i choose a group containing i and no other shortcut present in the target. A group witnessing an absent bit contains no target shortcut, so it detects any addition of that bit. If changes only remove shortcuts, use the group witnessing a removed bit.

Each present shortcut needs its own group. One additional group covers every absent shortcut if any are absent. The optimum is zero on zero leaves. The example has one shortcut among four leaves and uses two groups.

For a finite corpus, apply this test at every successful hit. This suffices to preserve equality to each demand on all successful acquisitions. If every one-bit neighbor of each demand occurs among the acquisitions, it is necessary as well. A sparse corpus can require fewer distinctions. With this support and decidable equality on the two fixed observation labels, checked combines the exact criterion with binary all-budget transfer.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchPool.checked
python3.13 -B research/lean/historybranchpool_controls.py
```
