Sol moment88 fresh logic review. Asked whether exponential moment of number of revealed bits equals trace count and about replacing it by individual bit reach marginals. Cost unknown. One proof.

For a trace t, let R_t be the set of distinct source bits it reveals. Its fiber consists exactly of the assignments that agree with its recorded values on R_t. Every such assignment reproduces the same answers and successor names from the starting name through closure. Thus the uniform probability of t is 2^(-|R_t|), and each trace contributes exactly 1 to the expectation.

Individual reach marginals can leave an exponential ambiguity. Always reveal m independent gate bits. In one lookup, the first gate controls whether all m payload bits are reached. In another, gate i controls payload bit i. Both give every gate reach probability 1 and every payload bit reach probability 1/2, yet the trace counts are 2^m(1+2^m)/2 and 2^m(3/2)^m, respectively.
