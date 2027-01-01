# What a fixed repetition pattern can reveal

`Envelope.HistoryShape.law` treats a word as a pattern. For example, [7,2,7] permits any first ID, a **different** second ID and a repeat of the first. The user supplies an injective naming on the symbols in the pattern. The observer sees the ordered maximal IDs and the winner ID or absence on both raw and maximal inputs.

Under the common old ID bound in [HISTORYCAPS.md](HISTORYCAPS.md), two histories agree on all common legal separated extensions of a mixed pattern exactly when

* visible reachability agrees, including the diagonal
* the optimum (total cost, ID) or absence agrees on every visible relabeling of the raw pattern
* it also agrees on every visible relabeling of every ordered subset of two or more distinct first occurrences.

Allow **collisions** in both score tests. Two fresh IDs can enter at the same old ID. The caller's naming still has to be injective. Choose a shortest entry consistently for each queried ID and fixed destination. Reduction preserves first-occurrence order, so the last test covers all reduced comparisons. Conversely, give each surviving class its own fresh tip with a parent at its intended entry and a second parent on a chain to a common late root. Make each unwanted class a parentless vertex reached from just the first surviving tip. These extra vertices drop from the list and cannot compete on the remaining inputs.

`policy` handles any family of patterns, with no closure requirement. For zero or one distinct symbol, `alone` only requires the old winner ID or absence on constant words of that length. This is automatic below two positions. `singleCap` covers all words up to a length limit under a single distinct ID cap.

## Why a proper subset can matter

Use two visible labels A and B. Realize these lengths by unit paths with private interiors and three terminal IDs ordered x < y < z.

| Source | x | y | z |
|---|---:|---:|---:|
| A | 1 | 9 | 4 in one graph, 5 in the other |
| B | 9 | 1 | 5 |

Use [1,2,0,1,2,2,2]. All eight assignments to A and B agree on the raw word and all eight agree on [1,2,0]. On [1,0] mapped to [A,B], z wins at 9 in the first graph and x wins at 10 in the second. The probe below returns the tip IDs for the caller. Class 2 drops. The reduced winner is z or root 40 respectively. Both raw comparisons are absent.

```lean
import ShapeLaw
open Envelope Envelope.HistoryCaps Envelope.HistoryShape
#check policy
#eval [1,2,0,1,2,2,2].map (tip 40 9)
#eval (wire [1,2,0,1,2,2,2] [1,0] 40 9 1
  (fun i => if i=1 then 3 else 4)
  (fun i => if i=1 then 4 else 5)).parents (tip 40 9 1)
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryShape.policy
python3.13 -B research/lean/historyshape_controls.py
```

Lean proves the general criterion and emits the graph rows. Python scores the example and the finite panels independently. The Vepo fixture supplies only old edges and ranks. The histories with altered links and the continuation graphs are simulated.
