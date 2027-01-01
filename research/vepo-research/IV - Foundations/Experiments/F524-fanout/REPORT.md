# Exponential per-task width is necessary for a population quantity

Saved cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 385aaea37a53894de8be1ce3fd3bef20ced60fece6cd825d951a7e6e002e9e4f.

F523 model, trials indexed by [8]^d with independent conditional sources on every Cartesian box of four symbols per axis plus private randomness. N=9^d independent tasks. Target μ=E x², no unbiasedness requirement. With at most s probes per task even with arbitrary interleaved adaptation, expected absolute minimax error satisfies

    risk ≥ c · 3^{−d} exp(d/1000) / √(s √d).

Thus attaining the full-observation order 3^{−d} requires s≥c' exp(d/500)/√d. F519 suffices with O((4/3)^d) per task by averaging independent bounded-second-moment scores. The constants in the exponents leave a substantial gap. This lower bound is for the actual population, extending beyond F519–520's requirement to compute one designated statistic.

## Analytic separation

Take any F523 dual feasible H with D the total diagonal price and M its entrywise absolute sum. Let f(z)=∑ H_ij z^{h(i,j)} for Hamming distance h. Then f(1)=1 and

    |f(z)|≤M max(1,|z|)^d,
    |f(z)|≤D ((|7z−3|+|7z+1|)/4)^d.

Indeed for each axis take the correlation matrix with diagonal one and common off-diagonal either 3/7 or −1/7. These are sums of PSD blocks on four-subsets by averaging rank-one constant blocks or regular simplex blocks. Their tensor products belong to K, have unit diagonal and pair with H between zero and D. Interpolating each off-diagonal z with weights (7z+1)/4 and (3−7z)/4 yields the second bound by multilinearity.

Around z=1+w, |w|=ρ=1/24, a=Re w. On the right semicircle log max(1,|z|)≤a+ρ²/2. On the left,

    log((|7z−3|+|7z+1|)/12) ≤ 7a/6 +49ρ²/64

by the tangent inequality for the square root at the squared focal distances 4² and 8². Average log|f| around the circle. Its mean is nonnegative since f(1)=1. The two linear terms contribute −ρ/(6π) and the quadratic terms at most 81ρ²/128. Therefore

    √(M · 3^d D) ≥ exp(d/1000).

Sol derived a consistent bound with a smaller circle. For 0<η≤1, D+η∑_{i≠j}|H_ij|≥(D+ηM)/2 since diagonal sum ≤D. Thus T(η)≥exp(d/1000)√(η/3^d). Compare the complex-analytic evaluation of estimation programs in [Polyanskiy, Suresh and Wu](https://arxiv.org/pdf/1702.05574). The two different growth bounds here arise from the signed observation cost and the source incidence cone.

## From probes to risk

Take η=3^{−d}/(s√d). Use the two F523 Gaussian constructions from an optimum for this η. Their unthresholded covariances dominate (7/8)I and differ entrywise by ≤η/8. For any one task, fixing all other tapes under the first population and the scheduler seed yields an adaptive s-query rule. The F520 Gaussian KL bound and data processing apply to this induced rule. The joint KL is the sum of expected local KL values by the stopped transcript factorization from F512. In particular it is bounded by

    N s² η² (ln(2·8^d)+1)/49 < 1/8.

Both populations respect the source constraints. Their targets differ by at least T(η)/(4π), hence the two-point bound proves the claim.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt, 345464 presummed units per pass, 690928 with replay. Rational certificate uses π<22/7. Exact corner contractions and interpolation checked through d=30. Numerical circle quadratures suggest larger constants (0.01453 near radius 0.4) but are not used as certificates. Inference unknown. Next determine how much of the exponential lower bound reflects a real optimization opportunity and how much is slack in the circle inequality.
