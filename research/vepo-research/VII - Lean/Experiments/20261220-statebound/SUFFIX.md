# Finding independent parts of a long file

Round 16 Possibility asks when a solver can derive local costs without enumerating every mask. For a fixed target and a file made of binary choices, `CutModel.Alignment.Residual.groups` computes the finest partition of the decisions that gives an additive insertion/deletion cost. Start with `SuffixComponents.lean` and `SuffixStates.lean`. The former proves correctness, and the latter bounds the number of states retained at a boundary.

## Model a file

Map each different LF record to a different letter of type `Option Nat`. A `Site` contains a natural decision index and two lists of letters. Use identical alternatives for fixed text. Reuse an index for every occurrence of the same decision. A complete assignment chooses the off or on list at each site. The assignment space is the full cube on the indices after equating copies. Additional constraints can tie components together.

```lean
import SuffixComponents
open CutModel.Records CutModel.Alignment.Residual
def sites : List Site := [⟨0,[none],[]⟩,⟨1,[none],[]⟩,⟨2,[none],[]⟩]
#eval (interactions [none] sites 0 1).mergeSort
#eval ([0,1,2].map (groups [none] sites)).eraseDups.length
```

The possible differences are 0 and 2. There is one component. When the third site still emits its record, the first two choices do not interact. Removing that record exposes the interaction. Checking only the all-off assignment misses it.

## Use the results

* `interactionsLaw` computes every attainable value of cost(00) + cost(11) − cost(01) − cost(10) at a common background assignment. Counts of assignments are discarded. The four longest-common-subsequence rows suffice because source length contributes zero to this difference.
* `finestLaw` characterizes all partitions allowing additive costs. Two decisions with a nonzero difference in any context must stay together. Take connected components and optionally merge components. Compare groups by equality of their labels. Label values are incidental.
* `telescope` and `partsLocal` give the terms for each component relative to the all-off cost. The number of components says nothing about whether any single component is easy to optimize.
* `complete` identifies exactly what arbitrary prepends observe about one suffix. For exact distance include the source length as in `distance`. For differences up to a constant see `offset`. With a restricted menu fewer rows may suffice.
* `sharp` gives at most 2^n rows for n target records, attained over arbitrary sources exactly when no target letter repeats. Reconstructing a representative from score drops can fail when letters repeat. See `dropsFail`.
* `quadStates` bounds the number of retained states for one pair by 2^(4n+b), with b distinct decisions having sites on both sides of the boundary. The fixed order of repeated occurrences is part of the trace. This count excludes intermediate lists, equality checks and work across pairs. Large targets or many live decisions can still give exponential bounds.

Run `python3.13 -B research/lean/suffix_controls.py` from the private Slot. It uses the pinned wrapper and temporary build storage. The disposable Vepo check verifies marker contents across eight masks. The distance and partition checks use independent Python calculations on those contents. Native hunk extraction, constraints, compilation and optimization remain outside the correspondence test.

