# Sharp nonadaptive complexity at quadratic noise

Saved 99e7a9fe9475a2849873654cc97027738536dbef04611c16ce4a6827c1348bc7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence f1886b7f87344444f96a52650aae428079e85f6a08da95dd35362da96bd36e43. F398 numerical oracle, fixed d≥2 and fixed upper bound r≥5 on total readings. Recover the entire signed reward-difference function within ε. For sufficiently small fixed c>0 and adversarial error ≤cε² per answer the nonadaptive query complexity is Θ_(d,r,c)(log(1/ε)). This includes bounded-error randomization. It prices simultaneous estimation of all decisions, potentially harder than estimating the supremum alone. The upper construction is existential with no efficient decoding guarantee. It combines multiscale approximation as in [Weed and Bach](https://arxiv.org/pdf/1707.00087) with sparse support and legal convex probes.

## Upper bound

Use dyadic grids h=1,2,...,H (doubling), H the first power ≥64d/ε. F398's cumulative-coordinate simplices are nested since every old wall (a coordinate or coordinate difference equal to a grid multiple) is a union of finer faces. For a difference μ of two candidate signed posterior laws let m_h be its interpolated signed grid masses. Total original variation is ≤4, and each grid has at most 2dr nonzero masses.

For any decision integrand, its piecewise linear interpolant at scale h has uniform error ≤2d/h on the posterior simplex by F398. At a fine vertex the difference of successive interpolants is ≤4d/h. Integrate the telescoping series against μ, using nestedness and the bound d at the coarsest level. This gives

    |decision discrepancy| ≤ 8d/H + 4d Σ_h ‖m_h‖₁ / h.

At each scale construct the F398 convex score with independent fair bits for vertex data, replacing L by d+1. To justify this constant, let D be maximum coordinate distance in grid units from a simplex lower corner to an outside grid vertex. At D=1 the integer base gap ≥1 suffices against the affine extrapolation ≤d. For D≥2 the base gap is ≥D(D−1) from one coordinate square and extrapolation ≤1+(d−1)D. The resulting pure-state plane values have absolute magnitude ≤C_d h² by adjacent differences of squares. Normalize by a common bound at each scale.

Sum the normalized convex scores with weights w_h=2^(−ceil(log₂(H/h)/2))/4. These sum to at most one and are comparable to √(h/H). The combined test is legal because the weighted sum of maxima equals a maximum over action tuples. Nestedness even permits retaining just one active tuple per finest simplex. Conditional on every other bit, a vertex bit changes the signed candidate discrepancy in this score by w_h times its signed interpolated mass divided by 2C_d h².

If the two functionals differ by ≥ε/2 somewhere, at least one such change is ≥κ_(d,r) ε². Indeed if every change is smaller, substituting the resulting individual mass bounds in the telescoping inequality adds at most a constant times κ ε² Σ_h h/w_h = O_(d,r)(κ ε² H), a contradiction for small κ. Hence each independent score separates this pair by at least κ ε²/2 with probability ≥1/2.

Take a finite net of the channel pairs to uniform decision error ≤κ ε²/32. Rounding each row to a fine probability grid suffices by coupling. Its size is polynomial in 1/ε at fixed dimensions. A union bound on net pairs therefore gives a fixed list of O(log(1/ε)) scores separating every net pair differing by ≥ε/2. Fit any net point consistent with the scores to within (κ/32+c)ε². The true nearby net point fits, and a far one cannot fit for small c. This yields the simultaneous guarantee.

## Lower bound

Use two regimes, duplicating a row for extras. Under equal reference prior take B with equal posterior masses at t and 1−t. A splits the first into equal halves at t±h with h=12ε. The means are 1/2, so multiplying posterior coordinates by twice their masses gives legitimate channel columns. Choose N=Θ(1/ε) centers in [1/3,2/3] with disjoint intervals. Under any prior and menu the integrand is convex piecewise linear with slope variation ≤2, still true after grouping duplicated regimes. At center j the difference D_j is one quarter the integral against its curvature of the tent (h−|x−t_j|)_+. Thus Σ_j D_j≤h/2. Yet the targeted score max(t_j,x) gives h/4 at j and zero at all other centers. Uniform recovery must distinguish the centers.

Let the oracle round down in units cε². The nonnegative integer answer codes for each fixed query sum over centers to O_c(N). Across Q nonadaptive queries at least two thirds of the centers have total code weight O_c(Q). Stars and bars bounds the number of these transcripts by exp(O_c(Q)). At most one center can be recovered correctly per transcript. Under a uniform center this yields success ≤1/3+exp(O_c(Q))/N even after averaging over random seeds. Sol noise399 supplied this counting argument. Hence Q=Ω_c(log N).

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Exact plane inequalities at h=2,4,8 in two cumulative coordinates for all local binary data. Seed 399 checks 11,22,43 localized split candidates at resolutions 64,128,256, with 24,28,32 random numerical probes and minimum separations times squared resolution 1/80,1/80,3/160. 584016 units with replay. Inference unknown. Next test the benefit of feedback on this family.
