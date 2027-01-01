# One distinct count recovers all the information used by the trim reduction

For every explicit binary menu list M of P sites and every d≥4, **EndTrim.Tags.oneCall** proves the following identity.

Let F(a,b) count distinct words of A^a M A^b at deficit d from maximum length. Each A emits 0 or 00 and each B emits 00 or 01. Let U be F(d−1,d)+F(d,d−1)−F(d,d)−F(d−1,d−1). Use

    L = P + floor(log₂ d) + 5
    T = 2^L
    Q = A B^L A B^(2L+1) A^(d−2) M A^(d−1) B^(3L) A

Ask once for N, the number of distinct words of Q of length 2|Q|−d. Read three signed digits e,b,c of N in base T, starting at the units digit. For each digit take (N+T/2) mod T less T/2, then subtract the digit and divide by T. Return **e+2b−c**. The result is exactly U.

The query has 7P+2d+6 floor(log₂ d)+31 sites, at most 7 times the explicitly padded source size plus 31. Writing Q, specifying the length and decoding the result require polynomial time. There are at most 2^|Q| choice vectors. The reference definition texts enumerates them to specify semantics. The reduction only needs the answer.

For M=BBBABBB and d=4 there are 100 query sites. At length 196 the independent parser returned 85841686776122136488975859581. Lean decodes this to 1.

    import TagOne
    open EndTrim EndTrim.Tags
    def sample := [true,true,true,false,true,true,true]
    #eval (instanceWord sample 4).length
    #eval recoverCount sample 4 85841686776122136488975859581
    #eval signed sample 3 3 4
    #print axioms EndTrim.Tags.oneCall

## Proof map

TRIMS.md gives the original derivation with longer guards. The following results finish the encoding argument and reduce the length.

| Files | What to check |
|---|---|
| TagSplit through TagUnique | cut and paste characterize actual words in both directions. uniqueOutput rules out different source words producing the same three slices. |
| TagGrid through TagMasks | The free positions are arithmetic progressions. Two extreme placements of the second run share q−1 free bits for q≥1, where q is the length of this run. |
| TagActive through TagMeasure | leftCount accounts for all four families and rightCount combines two right parities with one common zero word. |
| TagCopies through TagCount | Count each compatible pair of ends exactly once for each distinct source word, even with multiple derivations. |
| TagPacked and TagAggregate | The low digits combine as U. A right run of any length at least 3L puts its extra terms above those digits. |
| TagDigit and TagWidth | Each digit is bounded by six per old word. There are at most (d+1)2^P old words since a middle realization and left deficit determine the right deficit. Width L leaves room for both signs. |
| TagOne | extractCount works for any width n satisfying 12F(d,d)<2^n and right run length at least 3n. oneCall chooses a width directly from the input. |

## Scope

Round 16 Algebra uses its three counts only to form U. Its graph instances have d=2q≥4. Applying the identity before the released postprocessing gives a single-call polynomial-time reduction conditional on that graph argument. The theorem itself requires no palindrome or spacing hypotheses and proves an exact count identity. The underlying clique reduction and its complexity analysis have separate proof obligations. There is no claim of a parsimonious map.

    python3.13 -B research/lean/tag_controls.py

This also runs a disposable Vepo test. It saves the Lean-generated query sequences as LF-delimited menu bits and the deficits separately, verifies the bytes at the saved revision, and counts via an independent parser. It tests storage and the arithmetic, without assuming that Vepo implements this counting problem.
