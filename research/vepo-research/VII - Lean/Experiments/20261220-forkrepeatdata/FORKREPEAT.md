# Two labels per port suffice

For the [same fixed question and two answers](FORKSLOTS.md), charge only distinct labels in the raw input word. With N ports, the exact price under Space and B≤T is **2N**. This holds for both a Boolean decision faithful to the observations and separation of the model from all negatives. The upper bound needs only Domain and B≤T.

Reuse the ladder with C=min(h,T−N) and M=max(N,C−1) if every port precedes i, M=max(N,C) otherwise. Retain its whole chain. Supply M−N+1 copies of the middle word and just the N upper tips indexed by ports. The ordered maximal word is exactly those N tips. This uses (M−N+2)N positions. Optimality here applies to the count of distinct labels. The extra extension rows still need to be printed.

## Why repetitions work

The middle input corresponding to a visible rival saves that rival one step on every copy. Every other middle input costs the rival at least as much as i. A path to the omitted port on an upper input can recover the savings. Lean's `ForkRepeat.horizon` gives both directions. With r+1 copies, the two picks agree with the target exactly when pure observations agree through length N+r+1. This needs bounded unit rows, Domain, i below T, the ports among the upper row indices, and an index list of length at least N+r. It needs no acyclicity assumption.

## A short chain gives a wrong decision

```lean
import RepeatTrim
open Envelope
#check ForkRepeat.price
#check ForkRepeat.decideLaw
#eval ForkRepeat.run [2,3,4] 9 1 6 [(2,1),(3,1),(4,1)]
#eval ForkLadder.accept [(2,1),(3,1),(4,1)] (ForkRepeat.emit [2,3,4] [2,3,4] 9 1 3)
```

The answers are true and false on the same star. Both packets have six distinct labels and 15 occurrences. With the short chain a visible port wins 29 to 30. The reduced answer still selects i.

Use `run` with exposed walks bounded below T, Domain, B≤T and Fits (the acyclicity and hidden cover conditions). It filters old edges at T. Its theorem concerns the original graph. The unfiltered report theorem needs old sources below T. The fixture acquires old edges and ID order. Fresh labels, extensions, costs and injected faults are modeled.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkRepeat.decideLaw
python3.13 -B research/lean/forkrepeat_controls.py
```
