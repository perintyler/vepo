# Two entries always suffice for pair 513

The minimum worst-case number of entries needed for the complete set of root lookups is two. The result holds for the fixed minimum dictionary of navigate105, hence also when optimizing over all minimum dictionaries. One entry is impossible because all 56 file bits are jointly revealed and the minimum dictionary has 318583494148096 entries, below 2^56. Same frozen moment88 and whole87 inputs. Same spelling observer.

## A quotient by disagreements

Main always reads H comprising 43 of 56 bits. Its remaining read predicates on P depend only on C=(4,6,8,43,53) inside H. For a source x let q be its P values XOR their filling parities computed on H. A secondary misses the unique main entry iff it reads some j in P with q_j one and j outside the current main read set. Compute all 98 possibly affected roots' exact read predicates by backward propagation, one pass per digit. For each j in P take W_j the union of all bits b that any such root can read simultaneously with j on some source. Test by diagram conjunction. The union of W_j over the current disagreement bits outside main's read set contains the read sets of every missed root. Call this overestimate U. It depends on just C and q.

Six digits D=(4,6,8,9,42,43) of H lie outside every W_j. For each subset z of D use the main entry on x XOR z. It agrees on all of U iff each j of U outside the **new** main read set has q_j equal to the change in that filling parity. The change is its linear form applied to z. This follows because all modified bits are invisible and the new entry preserves everything read by its main trace. Sol joint108 confirmed the exact-union version and warned a superset can only certify sufficiency. This condition avoids demanding any parity change at digits newly read by main.

For each control assignment encode all 8192 q vectors as positions in bitsets. Compute the masks for membership in U, then intersect masks for failed shifts. Every intersection is empty. Thus one additional entry always suffices. This lifts [conditioned diagram queries](https://arxiv.org/abs/1106.1819) to a joint coverage proof by taking a small quotient of the input. It would cost exponentially many bits if many coordinates were not always read by the primary. The 262144 abstract inputs stand for all 2^56 sources. Work is quantified separately.

## Replay

Private 69ecd2b1b324aaa681e0ab85b71843987b09b85fa6fd8285f4407db5ad69f750, CPython 3.13.12. From Slot bash "$E/replay.sh" for joint108. Stages exercised individually, wrapper syntax checked. First pass inspects signatures. Second pass solves the exact union on 192 candidates of forced107, enumerating changes on controls then solving remaining linear equations. No contradiction in 7266613 edge visits. Third pass compiles columns. Fourth checks the exact shift solver against small exhaustive cubes then verifies the universal bound in 417693 graph visits, 2513 nodes, 7050 Apply entries and 2048 shift trials operating on bitsets of length 8192. No timing or compiler claim. Evidence d2ee3d2c3d6009ac79ece1008b6b0ee67e1cbdfe3c30856fe10e5faeda4fe306.

    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543

Next re-synthesize the other dictionaries, sharing filling equations between bits that cannot be required together on a missed lookup.
