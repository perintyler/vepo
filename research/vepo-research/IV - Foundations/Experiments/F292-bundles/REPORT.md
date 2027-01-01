# Universal conflict systems at seven chains and span fourteen

A proposal can require several exact positive count vectors. A selected set of proposals is compatible if a single word realizes their requirements under a public background of exact prefix counts and short diagnostic pairs. Proposals are requests. They are not guaranteed truthful observations from a single prior execution.

**Representation theorem.** For n≥1 every downward-closed family of subsets of n labeled proposals containing the empty set is realizable in this model with seven chains and w=14. If I is the total incidence of all minimal conflicts, O(n+I) actions and O(n+I) individual request and background records suffice. This counts records of bounded dimension, with indices of logarithmic bit length. A single request per proposal is outside this assertion.

The abstract representation of a monotone Boolean function by minimal true sets is standard, see [work on read-restricted monotone dualization](https://theory.stanford.edu/~nmishra/Papers/efficientReadRestrictedMonotoneCnfDnfDualizationLearningMembershipQueries.pdf). The additional statement is that these constraints can be implemented inside this fixed-window order model.

## Proof

For each minimal conflict E concatenate a separate F290 instance with |E| variable pins, one assigned to each incident proposal. A singleton uses a two-pin instance with the second pin fixed as background. A proposal requests all pins assigned to it. Add a private two-pin instance per proposal, with one pin requested solely by that proposal and one never requested. This optional tag makes all bundles distinct and nonempty, even for isolated proposals. Sol glue292 suggested this control.

Use fixed count vectors at every instance boundary and translate every local vector by the preceding totals. Translate occurrence numbers by their chain's preceding length. The interior negative queries remain distinct. Their ranks are strictly between the endpoints of their own instance. The public background is jointly realizable by leaving one variable pin absent in every instance. An activated conflict forces all its pins and thus impossibility in its own interval, irrespective of other intervals. If no conflict is activated, pick a missing pin in every instance and concatenate the associated single-deletion witnesses. Every join is from GABCMDFCMDFG to ABCMDGFCMDFG. Last-to-first gaps in ABCMDFG order are 11,11,7,7,7,8,6. This corrects three gap counts in the review. Every crossing window therefore meets every chain. Local comparisons survive translation. This proves both directions.

The same construction directly realizes an OR of conditions of the form “every group has a selected member.” Assign the same pin to all members of a group and use one instance per condition. With k disjoint groups of two, the 2^k minimal conflicts all have size k yet O(k) actions and records suffice. The exact unrestricted independent summary has k bits by F291, since one can encode every group coverage mask and challenge any group. Conflict list size alone does not measure representation size or communication.

## Checks

Run python3.13 -B compile.py here. The script checks every witness in each distinct instance size, validates the translated constraints on a maximal accepted selection in each compiled system, and compares the block test for every selection to its abstract specification. It uses the proved impossibility result for rejected sets. It tests all 167 clutters on four labeled vertices without the empty edge (2672 classifications), plus paired groups through k=7 with 128 minimal conflicts. 541318 units. Inference unknown. Saved 2eef28f6c6206be9aede28cad51eb77643ad6af7e5e7555d221ac8a783206793, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 9869bc410260c0e2b8bb2ab43162202e8a1a003bf31f48756ec5ea50514387ea.

Next derive the exact reusable summary for general bundles and compare with the rank of the compatibility matrix.
