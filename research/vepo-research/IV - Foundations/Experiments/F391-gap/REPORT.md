# Exact worst-case substitution certificates in Vepo

Saved 99e7a9fe9475a2849873654cc97027738536dbef04611c16ce4a6827c1348bc7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 11d9dd7ef95f596c5f8ba23536b7d34105abe338edde2fa0673f987fde686112. Guarded parent 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20. Added research/foundations/experiment_gap.py, test_experiment_gap.py and EXPERIMENT_GAP.md. Saved bytes and modes verified and named Slot synced at this head. This is an offline research adapter for small exact probability models.

## Why it works

The reward maximization uses one action per original reading since discarding unused actions leaves the original value unchanged and weakly reduces replacement value. For any such menu orient actions by the original optimal rule, duplicating actions if necessary. The LP in the guide credits acting directly on the original reading and allows an optimal rule on replacement readings. Arbitrary feasible LP rewards cannot exceed the desired gap because the original could optimize too. Weighted rewards and a subprior extend to a prior by adding mass with unchanged weighted rewards.

Dual prices K on the replacement value constraints are nonnegative with row sums ≤1. The dual variables on weighted reward bounds dominate the positive parts of A−BK entrywise and sum in each state to at most the objective. Completing rows preserves these inequalities. Thus the exact primal and dual yield both an attaining menu and a stochastic simulator with worst TV at most that value, checked without simplex in verify_gap. This implements the finite [randomization criterion](https://arxiv.org/pdf/1402.4884) by a dense exact tableau with [Bland pivots](https://people.ohio.edu/melkonia/math4620/bland.pdf). Basis slacks make zero costs and degeneracy harmless within the guard. No scalability claim.

Sol cert391 supplied the triangle control. The worst loss from removing the signal is 1/3 by selecting two possible causes, beating any prior for classification (≤1/4). Other checks include five necessary regimes, a very small rational directional gap, split columns, corrupted proofs and both resource guards.

## Verification

Python3.13.12 -B draft then saved module tests and guide passed. Direct python3.13 -B -m unittest discover -s research/foundations -v passed 349 tests. Run the first Python block in the guide with research/foundations on the import path. Fewer than 100 solve calls including one replay of both guide and module tests, each bounded by the plan. Vepo syntax clean on all 140 Python files. CHECK_CHANGED_FILES covering these three paths with vepo check on the saved ID passed Rust formatting only. Cargo.lock environment warning retained. Inference unknown. Next ask which diagnostic witnesses can actually be realized by deterministic worker allocation.
