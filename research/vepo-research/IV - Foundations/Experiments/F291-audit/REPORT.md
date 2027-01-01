# Transfer audit and the exact cost of overlapping responsibilities

## Independent audit of F290

Use the 12-action blocks of F290 and retain all cross-block inequalities on the first seven actions including A and B successor gaps. Drop other restrictions on repeated letters for the upper test. For each permutation keep the tuple

    (min(A,B), C, M, D).

The test for a destination requires this tuple to dominate its (max(A,B,C), M, D, F) minus two coordinatewise. Thus downward closure of each reachable set gives exact transitions in the relaxation, with no commitment to particular tail slots. A missing transition there proves impossibility even in the full model. Sol check291 independently verified the original boundary proof including the terminal exception for M. Positive existence follows from F290's explicit witnesses for one deletion and monotonicity for more deletions.

Run python3.13 -B verify.py. The complete 7! permutation search found exactly 2^k−1 feasible proposal subsets for k=2 through 12. At k=12 all 4096 subsets have distinct responses to the twelve single-coordinate challenges below. Transfer memoization reached 15 distinct state-set and input pairs across these checks. These state counts describe this particular relaxation.

## What must an independent agent retain?

The input is a set of proposed positive requirements relative to the public diagnostic background. The public problem includes all fixed cuts in F290. Identify each of the k variable cuts by its index. An agent can hold any subset X of the proposals it is allowed to supply. The coordinator must decide feasibility of their union for every input, including duplicates across agents. Summaries are computed independently and sent once. There is no access to the underlying proposals after summarization.

In F290 the union is infeasible precisely if it covers all k indices. When every agent can supply every proposal and there are at least two agents, each must distinguish all 2^k subsets. For any coordinate i, the others can supply all proposals except i. The answer reads the i-th membership bit. A k-bit mask is sufficient, even if summaries must themselves compose by union. By contrast, a complete incidence vector streamed in index order with absence explicitly observable needs just one Boolean for the decision. That streaming convention has already aggregated duplicates and established coverage by position. An arbitrary unordered stream of present indices requires k bits of exact state by the same continuation argument.

More generally suppose the public responsibility sets cover the k proposals. For one agent let s count its proposals also available elsewhere and p count its private ones. Its exact minimum number of message values is

    2^s + 1[p>0].

Any omission among private proposals guarantees feasibility, so all such inputs can share one message. Otherwise send the shared mask. Every shared coordinate can be challenged with all other agents supplying everything possible except that coordinate. A private omission is distinguished from every private-complete mask by supplying everything else. These per-agent minima hold simultaneously. Fixed-length bit costs are the ceilings of their binary logarithms. If some proposal has no supplier the output is constant. In particular a disjoint partition of duties needs only one bit per nonempty agent. verify.py checks rows of the shared-coordinate table for s=0 through 8 and the extra private state.

With public coins and worst-input error ε<1/2, a summary of at most b bits in a fixed b-bit field still satisfies b≥s(1−H₂(ε)), with H₂ binary entropy. Restrict to complete private coverage and independent uniform shared bits. For each coordinate the challenge decodes that bit from the message and coins with error at most ε. Its conditional entropy is at most H₂(ε) by encoding the decoder's error. Sum by subadditivity, subtract from s, and use the b-bit capacity of the field. This is the classical random access argument, compare [Nayak's stronger coding result](https://arxiv.org/pdf/quant-ph/9904093). The reduction here is from a concrete bounded-window interleaving constraint. No statement about arbitrary interactive protocols or language model token costs follows.

207184 units. Inference unknown. Saved 2eef28f6c6206be9aede28cad51eb77643ad6af7e5e7555d221ac8a783206793, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest b875fb75f402da0ea477c4f90c182355a7aa7b7b42634b92b1ef21348906151d.

Next ask which compatibility hypergraphs can be represented by bundles of these positive proposals and which combinatorial quantity controls general reusable summary cost.
