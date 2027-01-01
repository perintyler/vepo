# A sharp order of magnitude for the most frequent investigation

Treat a proposal as absent when its bit is one. A nonconstant monotone increasing Boolean compatibility function f has r nonzero terms in its real multilinear polynomial. This is exactly the rank of the union compatibility table in presence coordinates by F293. Pick a uniformly random supported monomial. The largest probability with which any input occurs is always at least 1/log₂(r+1), and examples attain O(1/log r). Thus no fixed positive fraction is guaranteed.

## Proof

Take a minimal set of bits whose joint zero forces f=0. Every term meets this set. By minimality, fixing every other bit to one leaves OR on this set. Substitution never increases sparsity, so its size is at most log₂(r+1). This is the monotone special case of the hitting-set viewpoint in [Knop, Lovett, McGuire and Yuan](https://arxiv.org/pdf/2010.08994). Averaging gives the lower bound.

For t≥3 vertices give each ordered pair i≠j an independent variable x_ij. Accept if some vertex has every outgoing bit one and at least one incoming bit one. Write G_i for the product of its outgoing bits. In the OR of all G_i, the only way to accept incorrectly is for one vertex to have every outgoing bit one and all its incoming bits zero. Such events are disjoint, since every other vertex is missing an outgoing bit. Hence subtract

    Σ_i G_i ∏_{j≠i} (1−x_ji)

from the OR polynomial. The singleton products G_i cancel. Products of two or more complete outgoing rows are distinct, and a single row with a nonempty subset of its incoming edges added has only that one complete row since t≥3. There are no further coincidences. With h=2^(t−1),

    r=2h−1−t+t(h−1).

Every x_ij occurs in h−1 multiple-row terms, h−1 single-row terms based at i and h/2 based at j. Its frequency times log₂ r tends to 5/2. In particular the half-frequency prediction already fails at t=4, where each coordinate occurs in 18 of 39 terms.

Sol probe297 independently refuted constant frequency using a different family. On six bits let f be false on sets of size at most two and on ten triples paired by complementation. The full coefficient vanishes and all degree-five coefficients are nonzero. Under disjoint recursive composition, an outer term of size l contributes exactly q^l distinct terms for inner sparsity q, since the inner constant is zero. Every outer bit is omitted from at least one degree-five term, driving the largest frequency down geometrically in depth. This establishes vanishing frequency independently of the directed construction.

## Adaptive evaluation

On iid fair bits the highest-frequency rule has expected work O(log²(r+1)). A zero drops all terms involving that bit, a one cannot increase the number. The potential equal to residual sparsity on nonconstant functions and zero on constants therefore contracts in expectation by a factor at most 1−1/(2 log₂(r+1)). Summing the geometric tail capped at one gives the bound. Sol also observed that revealing all of a minimal zero certificate simultaneously halves expected surviving terms per wave. These are upper bounds on bit probes, separate from the work of finding the frequencies or conflicts.

Run python3.13 -B exact.py and structured.py. On all 7579 nonconstant five-input functions, the smallest maximal frequency was 16/31. In 1040 functions even the best first bit among the most frequent was suboptimal with an optimal continuation. No such strict first-move error for largest influence was observed at five bits, though its worst tie rule loses a factor 53/49 over full decisions. The optimum uses a binary recursion over restrictions. The directed formula matched full truth tables for t=3,4 and explicit terms through t=12. Composition counts used exact integer powers and displayed rounded ratios. 291736+108214 units. Inference unknown. Saved 20ffd1dec5291017ce9c4dd290c67da9d32d3cc65519053f653b38244d393e29, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 6df3525dad90766f12f822e271a47549d1868a3163790364069b475969b68bb6.

Next test how far either local choice can be from optimum.
