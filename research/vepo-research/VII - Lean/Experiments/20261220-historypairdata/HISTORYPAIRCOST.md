# A lower bound for two inputs

```lean
import PairLower
open Envelope Envelope.HistoryPairCost
#check joint
#check expensive
#check observed
#check free
#check lower
#check pair
```

Let C be the maximum allowed shortest distance from exposed sites. For C at least two, any successful source family of words of **length at most two** needs at least **2C + 1 fresh sites** to certify a target with a mixed word, at least two exposed slots and at least two target parents. This is a necessity theorem. It holds for every source parent limit.

Compare sites 0 and 1 that reach themselves at zero and a shared hidden site 2 at costs C and C. Shorten the first cost by one. For a rival to win, its two paths cannot share a departure site. Such a site would itself be cheaper. Their combined length is therefore at most the fresh count. Winning paths to 2 must enter different roots. With two fresh inputs their combined cost is at least 2C + 1. A single old input restricts the rival to an exposed site that wins ties at 2C. Both observations and the simultaneous survivor list agree, even if the source has unrestricted branching.

At C = 2, a chain of four new sites ending at 0 with an extra edge from the outermost tip to 1 illustrates why length matters. On [0,tip] the winner stays 0, while on [0,tip,tip] the winner switches from 0 to 2. Repetition uses the same two distinct sites.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPairCost.pair
python3.13 -B research/lean/historypaircost_controls.py
```

The graph controls use a printed realization and separate rank examples. They do not establish behavior of the Rust history implementation.
