# Full-capacity dictionary placement

Saved 148a3f3c095fb41ccaae44be873a849c453a7098855b00c58b04fc0f9384be60, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ab310fd0c96e304435b957ef08c539ef08a7d6ce5e33ecd09827949f999ed891. Guarded parent d361a88c04521d12594009694683aefa0fb05cfe1ccb5e5d0cb96d651a6436d3. New research/foundations paths full_triples.py, test_full_triples.py and FULL_TRIPLES.md. Confirmed saved bytes, modes, full ID and named Slot sync. This offline companion to F440 fills all three groups at D=floor(width/3) triples, with no live repository mutation.

## Implementation invariant

First run the cyclic planner with a trusted provider. Use only the lanes and fixed site preferences to select F443 exclusions. The greatest outer ID of each preference suffices for the optimal repair count. For different preferences any displaced witness of the same type works. The only case that requires the same-preference test for F443 optimality is the all-one displacement cycle. There is exactly one loser per preference in that case, and a later winning witness, when needed, is retained by taking the greatest ID. In general some valid exclusions may be missed for a central winner with an earlier displaced partner candidate. The optimality argument depends on the different-preference certificates outside the all-one case.

For a fixed center, two distinct central endpoints per side suffice by Sol full444's union-size argument. Examine the two possible conflicts with dummy alternatives for a singleton probe. Assign unshared slots arbitrarily. A true singleton response identifies a partner, making the second candidate of its lane safe. At most two probes are sent in a single follow-up batch. The index remains serial and the guarantee is only for the declared triples. See F441–443 for the [decision-tree model](https://homepages.cwi.nl/~rdewolf/publ/qc/dectree.pdf).

## Validation

Draft and saved examples and the three new tests passed under Python3.13.12 -B. Both passes exercised 188340 generated sites each. Exhaustion through four triples matched F443 repair counts and disjoint writes. Seed 444 over even widths 6 through 44 gave exact recovery over 867 windows per pass. Direct python3.13 -B -m unittest discover -s research/foundations -v passed 375 tests. All 152 syntax files clean. CHECK_CHANGED_FILES listing the three paths and vepo check at the full ID ran Rust formatting only, retaining the Cargo.lock environment warning. Inference unknown. Next audit larger classes for the asymmetric witness case.
