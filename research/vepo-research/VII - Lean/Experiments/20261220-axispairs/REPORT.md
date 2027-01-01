# Which necessary probes survive an independent product?

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05, fixed comparator probes. A general criterion for the mechanism behind the single differing query. [Crowston et al., §1](https://arxiv.org/pdf/1212.0117) study minimum test covers. Work on equivalence classes of complete response profiles to obtain the item set of that problem. The question here concerns simultaneous indispensability under taking all pairwise conjunctions. Compare profileproduct, where minimum size added under weaker assumptions. No native or timing claim. Costs unknown.

## Machine checked

In Shared.Profiles.Rect, bare means there is a state satisfying only universal tests. An identifying family determines the complete profile and is least if contained in every identifying family. Aliases collapse to their common support. A probe is forced iff two profiles differ only on that probe. A least family exists iff the forced supports identify.

AxesOnly assumes both factors contain truth. In the independent product the forced supports are exactly the left forced supports paired with truth if the right side has a bare state, and symmetrically on the right. A forced rectangle has a private pair. At least one component changes and its pure probe also separates, so the rectangle equals that pure probe. Any further test true on the opposite point would give a second separation. Conversely pair a factor witness with a bare state on the other side.

ProductLeast gives the exact criterion on nonempty spaces. Each factor with at least two distinct profiles must have a least family and the opposite factor must have a bare state. BasisProduct and fixed give a reusable construction, a duplicate-free list of the two lifted families and an exact budget when both factors have bare states. The type auditor notes that the stronger construction assumptions are unnecessary for the general existence test. If either state type is empty there are no pairs to separate.

## Negative case

Sol independently found the two by three example. On the left use one bit with both values. On the right use two bits with responses 01, 10, 11. Both factors have least families, yet no right point turns off both nontruth tests. No left axis test is forced in the product. axes_control.py checked 225 pairs of domains by deleting each distinct support, including dead tests and collapsed aliases. 177 products have a least family. In 19 cases both factors have least families and the product has none.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3484 from a9fb959a62bd2ff7cf0c6819f1338de334df514dc9890c7f4397e9ad6ab00014 to 4307b1756b1751feb39640b506889f5070c5fde33fe93e53a34015e375c16326. Sync and all 1066 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 914 modules, 4,013 theorems. Dependencies overlap, propext 3798, Classical.choice 3449, Quot.sound 3610, axiom-free 211.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-axispairs/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/axes_control.py
    CHECK_CHANGED_FILES="$(vepo ls 4307b1756b1751feb39640b506889f5070c5fde33fe93e53a34015e375c16326 research/lean)" vepo check

Next apply the product criterion to the F05 comparator.
