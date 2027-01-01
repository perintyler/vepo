# Rational design with at most two sampled trials

Saved aadb80eeffb72cdc66c514d5c9d07d6bea2d91351a06f77c46efb64548e7c79c, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0aeea9cca2855d5c3af9af7504fc30f01e4b2387d0f1c2e065ad49d04d01efb0. Parent cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671. Guarded addition of pair_design.py, test_pair_design.py and PAIR_DESIGN.md under research/foundations.

## Procedure

F525's layout and statistical assumptions apply. For N tasks set η=1/floor(√N). Let K be its corner matrix. Minimize

    ||Ka||∞ + η ∑_{h>0}|a_h|   subject to ∑a_h=1.

On one task, draw h>0 with probability proportional to |a_h|, generate the left index uniformly and choose h axes without replacement by sequential inclusion with probability remaining/available. Each changes by an independent uniform nonzero residue mod eight. Return a₀ plus the sign product times sign(a_h) times the total absolute nonconstant weight. A constant needs no inspection. This gives the prescribed conditional mean over sampling. Bias against E x² is bounded by the first term using F525 and F516. The second bounds the standard deviation of an average on independent tasks. No claim about actual deployment or elapsed time.

Solve by maximizing coefficient sum in the unit objective ball. Splitting coefficients into positive and negative parts gives a feasible slack start. At optimality the signed differences of the two families of constraint prices divided by the objective give u with ||u||₁≤1 and |λ−(Kᵀu)_h|≤η, λ=∑u, as K has first column one. Then

    λ=uᵀKa + ∑_{h>0} a_h(λ−(Kᵀu)_h) ≤ ||Ka||∞ + η ∑_{h>0}|a_h|.

This is an independently checkable design lower bound, also derived by Sol. At the pivot cap the primal remains feasible after normalization or constant fallback. Interpolation at one with weights binom(d,j)2^j(−1)^{d−j}/3^d gives a lower certificate even when simplex has not converged. The guide distinguishes optimization of a bound from minimax risk. Compare affine risk optimization in [Juditsky and Nemirovski](https://arxiv.org/pdf/0908.3108).

## Verification

Explicit sync, immutable MCP and CLI bytes and mode checks passed. vepo check on three paths ran Rust formatting only, same host Cargo.lock warning. Saved syntax 174 clean Python paths. Python3.13.12 -B -m unittest discover -s research/foundations -v passed 427 tests. Draft and saved guide passed. Test charge 929600 for both runs, solver plus small branch tests. Checks cover every ordered distinct pair on every eight-sign tape, signed and multi-axis sampling, invalid dual, malformed labels and draws, zero/one pivot behavior and equal exact bounds at eight axes with 9^8 tasks. Inference unknown. Next derive stronger quantitative separation and test how side information changes the source assumptions.
