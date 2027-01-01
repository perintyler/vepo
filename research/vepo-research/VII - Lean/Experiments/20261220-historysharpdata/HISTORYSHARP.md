# When unary tests require one fresh vertex per class

```lean
import SharpFamily
open Envelope Envelope.HistorySharp
#eval exampleWord 5
#check five
#check threshold
#check full
#check family
```

The observable includes both raw and maximal winner IDs. The test pattern [0,0,1,2,3,4] requires five fresh vertices. For any fresh budget below five, there are two bounded unit histories on two exposed sites that agree for every injective naming of that pattern and every legal extension within budget, but disagree for the same pattern with five fresh vertices. Both sides permit at most one parent per fresh vertex.

The theorem `full` applies to every pattern whose width is at least five, differs from six and does not divide the raw length. The exposed cap can be any number at least two. Together with [the width upper bound](HISTORYHORIZON.md), this gives an exact worst-case threshold for each such pattern.

## Why all the vertices must be fresh

The auxiliary profile of length five has two copies of one site and three of another. An old menu distinguishes winners at exactly those proportions on mixed assignments. No projection of the raw six entries has these proportions. A proportional nonempty maximal projection must have at least five entries. Any old site retained in the maximal word can occur at most once in its projection. Otherwise a different retained entry reaches that old site, contradicting maximality. Both sites must occur at least twice, so every retained entry has to be fresh.

The density and coprimality hypotheses apply to the auxiliary profile. At length six there is no mixed profile using every site at least twice and having one count coprime to six. The 2 to 4 split compresses to 1 to 2. This argument leaves that width open.

## Replay

```sh
python3.13 -B research/lean/library.py check Envelope.HistorySharp.family
python3.13 -B research/lean/historysharp_controls.py
```

The proofs quantify over abstract bounded unit rows. The controls use separate explicit DAGs with a single deleted edge and a disposable fixture for label ranks. They check selected schedules. The Lean proof covers arbitrary unary chains.
