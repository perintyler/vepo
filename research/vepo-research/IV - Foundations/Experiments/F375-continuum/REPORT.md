# Equalizing expected round loads and the logarithmic coordination correction

Saved e08e828670dce2caf41ca603853721bf2383dea2568079f44330dce30148250a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 70430204b6703d47b90bdc355745c22b2ca6365d924adaa40b1112fa498f46fc. Take F373's zero-exponent frontier with equal workers across R rounds and uniform m-ary lists. Each certain local policy is described along its all-miss path by remaining fractions 1=s_0≥...≥s_R=1/m. Unneeded probes can be removed. Normalized expected work in round j, in units of m probes per copy, is y_j=s_(j−1)(s_(j−1)−s_j). Minimize maximum expected round work over mixtures of grid paths.

## Exact relaxation and rounding

Relax to real paths ending at δ in [0,1). For any distribution define t_j=√E s_j². By Cauchy–Schwarz, E y_j ≥ t_(j−1)(t_(j−1)−t_j). Thus one deterministic path weakly improves every load. For trial cap h, work backward from δ with

    t_(j−1) = (t_j + √(t_j² + 4h))/2.

This gives the largest possible predecessor, strictly increasing in the current value and h. There is a unique cap with initial value one, and all inequalities must be tight for optimality. The relaxed optimum h_R(δ) is the common load. Equality in Cauchy–Schwarz forces a deterministic path from the fixed start. Sol mix375 gave an independent positive-price proof by a weighted quadratic form, recorded in review.md.

For δ=1/m, draw a single offset U uniform on [0,1) and set each integer remainder to floor(m t_j+U). This gives valid nested counts, with at most R mixture components after combining duplicate paths. Each is unbiased, with variance ≤1/4. Adjacent counts have nonnegative covariance as increasing functions of the same variable. Consequently the true normalized capacity lies in

    [h_R(1/m), h_R(1/m) + 1/(4m²)].

This uses shared rounding of cumulative counts, related to [Knuth's work on rounding partial sums](https://doi.org/10.1137/S0895480194264757). The error bound uses the quadratic work law. A finite mixture can strictly improve on every deterministic grid allocation as in F373.

## Large R after large m

For fixed R let m grow first. The continuous inverse recursion gives limit h_R(0)=1/u_R² with u_0=0 and u_j=(u_(j−1)+√(u_(j−1)²+4))/2. Squaring u_(j−1)=u_j−1/u_j yields

    u_R² = 2R − Σ_(j=1)^R 1/u_j².

Each increment is in [1,2], giving u_j²≥j, hence u_j²=2j+O(log(j+1)). Therefore 1/u_j² differs from 1/(2j) by O(log(j+1)/j²), summable. Thus u_R²=2R−(log R)/2+O(1). Total normalized round allocation approaches one half with leading excess (log R)/(8R). This order of limits is important.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. 248 finite relaxations and shared offsets. Decimal bisection proposes paths, dyadic rational loads bound the common optimum between their minimum and maximum by backward monotonicity. Checked spread under 10^−18 in unnormalized product units and all two-round thresholds by exact formulas. Largest construction discrepancy against the lower enclosure about 0.249994 before normalization. This measures the proposed rounding, not the optimal integrality gap. Iteration through 65536 rounds illustrates the logarithmic term. 849156 units including replay. Inference unknown. Next reverse limits and identify the exact onset of zero wasted probes.
