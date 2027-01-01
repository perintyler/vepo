# Executable checker for cache policies

```lean
import HoldingChain
open Cache Cache.Holding

def sample : List (Arc Nat Nat Unit) :=
  [⟨0,(.ok 7,false),1⟩,⟨1,(.ok 7,true),2⟩]

#eval Holding.check sample [0] ⟨1,2,fun _ => 2⟩
#eval holding (table sample) 1
#eval Holding.check sample [1] ⟨1,2,fun _ => 2⟩
#check Holding.law
#check Holding.witness
#check Holding.sharp
```

The example returns true, [7] and false. Entering at 1 would require an immediate hit in an empty cache.

Supply a list of arcs, a list of initially empty labels, and a capacity with a weight per key. Equality must be decidable on labels and keys. The graph may include repeated edges, distinct error payloads, loops and disconnected components. Every supplied edge is binding. See HISTORYOBLIGATIONS.md for the observation contract.

The checker builds a table for each distinct successful key. Each synchronous round adds sources of required hits and propagates requirements across edges that cannot supply that key. Stop after as many rounds as there are distinct source labels. Each unfinished round strictly increases the number of marked sources. A chain ending with the only required hit can need every round. This bounds rounds of this algorithm.

On success, use `holding (table g) s` for each label s. These are exactly the forced keys and form a valid policy. On failure no policy exists under the stated observation contract. Graph extraction is a separate obligation.

```sh
python3.13 -B research/lean/library.py check Cache.Holding.sharp
python3.13 -B research/lean/historyobligationfinite_controls.py
```

The controls compare Lean decisions and resident sets with exhaustive assignments. The ranked example uses synthetic observation graphs over keys obtained from disposable fixture data.
