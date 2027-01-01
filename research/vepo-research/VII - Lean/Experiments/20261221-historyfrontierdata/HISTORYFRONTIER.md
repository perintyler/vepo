# Which reference changes need testing?

```lean
import FrontierLaw
open Envelope Envelope.HistoryFrontier
#check HistoryFrontier.criterion
#check HistoryFrontier.check
#check HistoryFrontier.law
#check HistoryFrontier.monotone
#eval steps (some (0,4))
#eval steps none
```

Fix a reference, a finite comparison list, and a list of words over the exposed interface. Every word has at least two occurrences. Inputs may repeat and winners can be hidden. Use the same numeric bound and unit-row conditions as the full history theorem in Observer.lean. Supply the exact reference optimum for each word, including absence. A comparison fails if it is **not substitutable under all continuations**.

Order the comparisons by improvement. G improves J if every cost available in J can be matched or reduced in G at the same input and same candidate ID. Edge additions suffice. Assume every comparison improves the reference. A failure is minimal when no other failure is strictly below it. Ties remain in the minimal set.

**The list of tests recognizes substitution throughout the comparison list exactly when every minimal failure fails at least one test.** This includes families where edges only appear together. The theorem gives a criterion. Determining the minimal failures may itself require full equivalence information.

More generally the relation need only be transitive and each intermediate optimum on a tested word must lie between the reference and the larger comparison. Direction may vary per word. The proof selects a minimal undetected failure. Any failure below it must be undetected too, since a value between two equal endpoints equals them.

## Raw observations

Given the reference ID c at integer score n, use the late fresh root in Probe.lean. Check that c wins at threshold n and, for n positive, does not win at n−1. For reference absence check raw absence directly. These checks require at most two answers per word. In the ID-only control the optimum goes from (4,0) to (2,1) to (2,0). The score test detects the return to ID 0 at a different cost.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryFrontier.monotone
python3.13 -B research/lean/historyfrontier_controls.py
```

The fixture reads real parent edges. The alternatives and threshold extensions are synthetic.
