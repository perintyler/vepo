# Preserve joint reply classes

```lean
import ViewJointBasisGraph
open Envelope Envelope.HistoryJointBasis
#check HistoryJointBasis.complete
#check HistoryJointBasis.jointIDs
#check HistoryJointBasis.two
#check HistoryJointBasis.padding
#check HistoryJointBasis.size
#check HistoryJointBasis.jointToRaw
#check HistoryJointBasis.reducedToJoint
```

The joint reply includes ordered maxima and both ID predicates. HISTORYVIEWPRINCIPAL.md gives the raw and reduced encodings. A raw probe can inadvertently split the reduced replies. At width two the raw pool still covers every centered joint class. At width three it misses a class containing all three singleton masks and excluding the mask with the first two bits set.

Use `poolFor n` to take two probes per mask, counting entries with multiplicity. The first tests the reduced support with depth one. Even on empty support, equality of joint replies to this question is exactly equality of the reduced bit. When both inputs are clean on a given support, the raw replies agree too.

The second probe includes every leaf once and then repeats the mask's set bits n + 1 times. For k set bits use depth (n + 1)k. One missing bit outweighs every contribution from the prefix. All inputs dirty on the original word stay dirty under this probe when k is positive. The proof only needs it in that case. The word length is n + 2(n + 1)k.

The result covers all widths and all legal words, with comparisons in both directions against raw and reduced observations. It does not establish a shortest joint list or require this particular padding scheme for every complete list.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryJointBasis.reducedToJoint
python3.13 -B research/lean/historyviewjointbasis_controls.py
```
