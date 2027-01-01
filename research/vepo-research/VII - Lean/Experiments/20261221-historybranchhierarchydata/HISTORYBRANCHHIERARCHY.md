# Acquisition requirements for three observation interfaces

```lean
import BranchHierarchyLaw
open Envelope Envelope.HistoryBranchHierarchy
#eval results pairTrace
#check HistoryBranchHierarchy.law
#check HistoryBranchHierarchy.equivalence
#check HistoryBranchHierarchy.chain
#check HistoryBranchHierarchy.exampleTrace
```

For each interface, ask whether **every** supported menu that distinguishes each successful hit from all distinct successful acquisitions also distinguishes it from every other pattern. The words use one common fixed extension. Patterns record missing shortcuts. Reduce each word to its ordered maximal sites for the reduced winner. Joint observations include the ordered sites and both winners.

Reduced words induce the same equality tests as leaf groups. Every group can be realized. For each bit i, project the hits away from i, keep every inclusion-maximal projection including ties, and require the i-flip of each corresponding hit. This criterion is necessary and sufficient. See HISTORYBRANCHAUGMENT.md for joint and raw.

The least additional sets at fixed hits nest by inclusion in the order reduced, joint, raw. If a maximal projection is empty, every hit lies in the empty versus singleton pair. Otherwise the flip has a shared positive bit and is required by joint support. At width three, the trace with hits and acquisitions 1 and 7 has these exact outputs.

| Interface | Add these masks |
| --- | --- |
| Reduced | 3, 5, 6 |
| Joint | 2, 3, 4, 5, 6 |
| Raw | 0, 2, 3, 4, 5, 6 |

An empty hit set needs no additions. Adding hits can change the comparison. With acquisitions 0, 3, 5, 6, 7 and only hit 0, joint needs 1, 2, 4. Promoting 7 to a hit eliminates those obligations. At width two with acquisitions 0, 1, 2 and only hit 0, promoting 1 adds the requirement for 3. The promotion checks are finite controls. The nesting theorem concerns a single unchanged corpus. No claim about native hit selection follows from these abstract traces.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchHierarchy.law
python3.13 -B research/lean/historybranchhierarchy_controls.py
```
