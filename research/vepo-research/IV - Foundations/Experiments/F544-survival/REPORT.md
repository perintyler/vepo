# A reliability constraint determines the second inspection depth

Saved e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 55dc3a45a32b9b207bad04becc78b79186e42bc00a4168948fa8d572b658bb16.

In the F543 ordered hazard problem with three rounds, the worst expected zero-error cost is at most

    n + n/(2a+3) + 2,
    a = ∫₀¹ exp(u) Q(u) du ≈ 2.05856117.

Here Q(u)=−log(1−u) on the lower half and Q(u)=2−Q(1−u) on the upper half. The value at the midpoint is immaterial. The excess rate ≈0.14050623 improves on 1/7. This solves a restricted continuum design problem. No claim of optimality among all inspections.

## Construction in units of the terminal excess

Use a uniform quantile u on one side and 1−u on the other. At the second wave the cumulative reach is T(u)=a+Q(u), so the two reaches sum to 2a+2. The first reach S solves S'=T−S with S(0)=0. The integrating factor and definition of a give S(1)=a. Since T is increasing, S rises to a. Use the F543 stopping policy in a length 2a+3 interval. A mark at depth x alone incurs the excess

    S−x if x<S, T−x if S≤x<T, and 1 otherwise.

For x in [0,a], expectation equals E S−x+∫_{S≤x}(T−S)du = E S = 1. For x=a+z with z≥0 the expectation is at most one precisely when Y=Q(u) satisfies

    E (Y−z)₊ ≤ Pr(Y>z).

This is the [new better than used in expectation condition](https://arxiv.org/pdf/1207.7311), here as a design constraint on verification rather than on lifetime data.

If the smaller of two depths x≤y lies below a, its side must hit by the second wave. The opposite side can preempt a second hit only by a first hit, costing at most a−y≤T−x. Ties stop cheaply. If both depths are at least a, their combined excess is bounded by the sum of their two singleton excesses minus one. This is equality unless both hit, when the actual excess is −1. Thus one is a valid bound for all inputs.

Scale by n/(2a+3), floor the two cumulative depths, and measure the mark depths at their one-based integer positions. At equality the reach includes the mark, a null event for the continuum sampler. A unique hit increases excess by at most one read over scaled overshoot. The terminal case adds at most two from rounding. This proves the bound.

## Optimality within the class

Consider identically distributed sides, S≤a≤T, complementary second reaches summing to 2a+2 and terminal cost one. Suppose singleton excess never exceeds one in expectation. Then Y=T−a is symmetric on [0,2] and satisfies the displayed reliability constraint. Order realizations by S and use conditional mean T(u), splitting atoms if needed. Let D=1−E S≥0 and W(u)=∫₀ᵘ(T−S). The early singleton inequalities give W(u)≤S(u)+D, taking right limits at atoms and using nonnegativity on any split atom. Then W'≤T−W+D. Integrating at one, where W(1)=a+D, and rearranging the T values increasingly against exp(u) gives

    a+D ≤ ∫₀¹ exp(u) Q_Y(u) du.

It remains to maximize this integral. For F the CDF on [0,1], symmetry and the constraint give F(x)+∫₀ˣF≤x. The candidate F* is 1−exp(−x) up to log 2 and one half to 1. This satisfies the constraint, and above one feasibility follows from bounded support. As Sol independently proved, the objective is 2e−∫₀¹g(F(x))dx for g(t)=exp(t)+exp(1−t). Write J for the integral from zero of F−F*. Then J'+J≤0 through log 2, whence J≤0 there. The weight −g'(F*) decreases to zero on this interval and vanishes thereafter. Integration by parts gives ∫−g'(F*)(F−F*)≤0. Strict convexity gives the claimed unique maximizing law. The feasible uniform law on [0,2] gives a=2, so the improvement is strict.

## Replay

Python3.13.12 -B offline.py reproduces first.txt with 1226502 presummed units inclusive. Numerical midpoint discretization only. All pairs of extreme marks on 20 and 36 indices, and all singletons at 12000 via affine range additions with 8192 offsets. The latter worst singleton excess was 1687.075927734375. Inference unknown. Next implement a finite sampler whose expected price can be checked independently of floating point accuracy.
