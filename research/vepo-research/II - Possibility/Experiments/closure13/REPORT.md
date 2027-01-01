# When a ternary edit rule costs only an implication

2026-12-19, closure13. The predicted higher-order gap failed on **all six** real formulas from obligations11. Every extracted ternary was already forced by a path of explicit binary implications. On broad hunks all 27 were directly subsumed. The whole-file control has two that require six edges. Zero guards are necessary here. Synthetic movement can still defeat every binary classifier on the original bits.

## Certificate and objective

Both uniform assignments are legal in the line contract. Thus every valid nontrivial unary or binary restriction on the original bits can only forbid 10 or 01, equivalently an implication. For a ternary with negative variables A and positive variables B, falsification sets A true and B false. The raw implication graph entails the clause iff some a in A reaches some b in B. One direction follows by transitivity. Otherwise the union of forward closures of A is a legal binary assignment missing every b. This gives a separating mask, though another ternary might also exclude it. A direct proof needs one path per clause. network.txt includes all paths. At most one linear traversal per distinct negative source suffices. The implementation uses breadth first search for short witnesses.

The complete binary relaxation can also be computed on a smooth decision circuit. At each node store the intersection of positive sets of its satisfying assignments. Products union these records because supports are disjoint. Alternatives intersect them. The same rules give outside records using sibling contributions at products, meeting all incoming alternatives. For a live positive literal i, its outside record plus i is exactly the set forced by i. This follows by marking the unique selected leaf as in obligations11. Unconstrained bits imply just themselves. On n bits and E circuit edges this costs O(E ceil(n/w)) word operations for w-bit words, plus compilation and output. Mutual implications identify equal variables. This richer computation was unnecessary for the real certificates. Direct raw reachability, individual conditioned propagation and circuit consequences agreed.

A graph of implications admits [maximum closure](https://publications.polymtl.ca/6083/1/EP-R-75-60_Picard.pdf). Source arcs pay positive benefits, sink arcs pay negated negative benefits. Implication arcs have capacity one greater than the sum of absolute benefits. A finite feasible cut below this threshold loses exactly the positive total minus the selected score. After max flow the reachable source side is contained in every minimum source side, hence supplies the smallest numeric optimal mask even at zero weights. Fixed cases use additional hard arcs. The direct optimizer needs neither a table of choices nor a decision diagram. This is a polynomial optimization result under a checked certificate, not a polynomial counting result.

## What stays hard

The mutual-reachability quotient is a poset. Every legal true set is an upset, identified by its minimal antichain. Counting is independent-set counting on a comparability graph, [#P-complete in general](https://arxiv.org/pdf/1808.09853). Our independent exact counter multiplies over disconnected components. Across complement components all cross edges exist, so add nonempty counts and one empty set. Otherwise exclude a highest-degree vertex or include it and exclude its neighborhood. The number of residuals can grow exponentially.

| Input | Binary arcs | Ternaries | Distinct BFS roots | Arc visits | SCCs incl free | Count branches | Flow arc visits original / perturbed |
|---|---:|---:|---:|---:|---:|---:|---:|
|16 hunks|1109|27|18|4972|1250|45|24944 / 32679|
|16 files|654|6|5|1648|77|7|11114 / 15305|
|8 hunks|186|3|3|5|331|44|2462 / 3446|
|8 files|88|0|0|0|34|7|817 / 3476|
|Delta hunks|4|0|0|0|32|0|38 / 127|
|Delta files|3|0|0|0|6|0|16 / 45|

All six exact counts and all twelve optimized score/mask pairs agreed with circuit evaluation. The largest instance had 5,829 comparable pairs, 1,461 memo states and 20,068 component-search row visits. The 45 antichain branching nodes and 106 DPLL decisions are different units. Counting requires discovery of the order. The transitive reference implementation scans each bit for each active pivot. Network costs exclude lexical extraction, shared with the earlier study. No timing or overall speedup claim.

## Beyond the successful shortcut

On failure of the full binary test, add all implied binary clauses and retain unresolved ternaries. Select one variable from the two same-sign positions in each. Any fixed assignment to this cover satisfies the corresponding clause or leaves a unit or implication after all fixed positions are removed. Thus k such variables suffice for 2^k maximum closure solves. This is a [strong backdoor](https://cgi.cse.unsw.edu.au/~sergeg/papers/GaspersMOSZ14.pdf) into the intersection of Horn and dual Horn. The cover is a sufficient syntactic criterion. Generating complete consequences can itself require hard inference. The same sufficient rule works on the original clauses without preprocessing.

A semantic guard set instead requires every fixed fiber to be closed under AND and OR. Nonempty closed fibers have minimum and maximum, giving fixed bits. For each remaining bit take the meet of models with that bit true. Its ones are the forced implications. Any assignment satisfying them and the fixed bits is the join of those least models for its true free bits and the minimum, hence legal. Thus the closure criterion is exact. A guard set must hit every difference set of two valid models having an invalid meet or join, and this is sufficient since an unhit difference means the two models occupy one fiber. Finding that set may be expensive.

The fresh Sol reviewer gave an unbounded separation. Use one d and h triples a,b,c each constrained by

    (¬a ∨ b ∨ ¬c) ∧ (¬a ∨ c ∨ d) ∧ (b ⇒ a) ∧ (d ⇒ a).

At d=0 each triple ranges independently over 000,001,111. At d=1 each ranges over 100,110,111. Each fiber is a product of chains. Joining 001 and 100 from different fibers violates the first clause. The semantic minimum is one. The displayed implications are the only proper binary ones by inspection of those independent choices. Removing a ternary permits 101 at d=1 or 100 at d=0, respectively. The h disjoint a,c edges require h syntactic guards, and choosing all c suffices.

## Checks and scope

All 4,096 mixed three-variable CNFs passed direct consequence, binary representability, guard and weighted checks. 3,917 had guard number zero, 177 one, and two needed two. The separation was checked through h=4. Independent moved providers through three groups needed one guard per group. One moved occurrence with gains (1,−1,−1) gives invalid binary optimum mask 1 with score 1 versus exact mask 0 at score 0. Empty constraints, ties and an infeasible fiber were included. 42,712 exhaustive masks and 34,284 pairs in oracle.py. No random inputs. Inference costs unknown.

Python 3.13.12. Frozen obligations11 EVIDENCE.sha256 digest 87bba349edeb5069ffa7f2d408302ac2c2aeb1cd13898db3b3d82887636ec054. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b, 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94, d6036f206787580a4b0f6d8548b43e1579589ecf, inherited Delta 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a. Assigned Delta c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae unchanged. Vepo clean 2bb27f6, prior configured runs stopped at the three nested lease cases. No new Rust checks. Evidence manifest SHA-256 1b032ad07abcadc97cf25372f508ddc733788ca6572445fc29c10cfae6b2ce28. From Experiments/closure13

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B analyze.py | diff - initial.txt
    for p in graph network oracle negative
    do
        python3.13 -B "$p.py" | diff - "$p.txt"
    done

The next test is a reusable certified optimizer with a strict higher-order fallback. Does the implication result transfer to held-out Vepo histories without changing the observation?
