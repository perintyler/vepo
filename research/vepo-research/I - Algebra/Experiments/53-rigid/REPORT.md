# Different LCS words give incomparable proposal families

Two input token sequences. Fix a longest common subsequence L and any embeddings. Keep its anchors and independently select either original gap between anchors, including ends. No length constraint. Ask if an optimizer can substitute another alignment while preserving the possible texts.

Every output contains L. **The subsequences guaranteed on all outputs are exactly the subsequences of L.** The two options at any gap have disjoint token sets. A shared token would extend L. For any desired word W not embedded in L, greedily track the matched prefix of W. In each gap choose an alternative omitting the next unmatched token. The greedy match can advance only on anchors and must therefore fail. This proof and the separating construction for equal-length W were supplied by fresh Sol rigid_review.

Consequently two distinct LCS words give incomparable families. Construct a separator each way by taking the other anchor word as demand. Even a client checking only universally ordered event presence can tell. The argument extends to any number of sources and arbitrary independent gap menus whenever no single token occurs in every option of a gap. For fixed embeddings the conclusion about incomparability needs distinct anchor words of equal length. In the earliest convention a word fixes its embedding.

## A different invariant for earliest embeddings

Relative to either source, record the set of first mismatch positions of outputs other than that source, treating an ended string as a mismatch with any remaining token. These are exactly the starts of differing gaps in that source. Nonempty alternatives cannot share their first token. If one is empty, the other cannot start with the next anchor by greedy choice. All earlier gaps can be held equal to the reference. These starts are strictly ordered. Zip the two lists. Before the first start there is only a common prefix. Between consecutive starts (append both ends), peel the longest common suffix of the corresponding slices. This is precisely the anchor run since the preceding differing gaps cannot end in the same token. Thus two short lists recover the entire alignment.

List containment alone does not characterize inclusion. For aba versus baaa the choice ba has start sets contained in those for aa, yet produces ba, excluded under aa. Restrict length and even the stronger theorem fails. On ab versus ba, either single-letter LCS gives exactly {ab,ba} at length two. Also edit distance between proposals need not be their weighted choice distance. With a vs R a R for R a long run of b, choices a R and R a flip both length-|R| gaps but need only delete and reinsert a. Unit insertion/deletion distance is two.

[Greenberg on LCS words versus embeddings](https://arxiv.org/abs/cs/0211001) addresses generation. Here the reductions concern exact languages of recombinations. The natural next question is computing the complete ordered-event guarantee of a general product of trace menus.

## Checks

At 13913b00c2c9492037253187c1b8052daef1c332a374f0800da8b74766980f1c, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6, set PYTHONPATH to 50-anchors and run python3.13 -B tiny.py here. Compare tiny.txt. Unordered distinct input pairs on binary words through six and ternary words through four. All 20,480 earliest alignments recovered, 108,572 outputs and 12,820 ordered comparisons with direct avoiding witnesses. 568 one-way start containments. At the first source's length there were 4,876 equality cases. This last result makes unrestricted separation insufficient for optimizing a constrained language.

Evidence manifest SHA-256 999e49c27fb6f924abe9a4e55ccaa01aa0810c2bc88b704c2f8498127d8e32f4.
