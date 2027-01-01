Fresh Sol relative91, reasoning only. Asked for proof or counterexample to pointwise complement and unconditional pruning. Cost unknown, proof and final.

Backward propagation is sound and complete at the least fixed point. For each assignment x, B becomes true exactly when an enabled path leads from B to a j-revealer and not A_j(x) holds. Pruning is safe because any such path through a vertex unconditionally reachable from A would also make the revealer reachable from A under x.

Non-tautologicity alone is insufficient. Give both A and B a single edge guarded by x_1 to the sole j-revealer. Then A_j=B_j=x_1, so an unconditional seed reports B even though no assignment satisfies B_j and not A_j.
