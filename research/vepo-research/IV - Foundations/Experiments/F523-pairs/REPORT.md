# The minimax price of two inspections per task

Saved cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 546d7d8a1bab868ff31dfb400a3f580361755abf086b30c968e1bbb8d91fcb2d.

In F516 let K be the sum of PSD cones supported on the declared reader sets R including singletons. Each task has conditionally independent source values and arbitrary local sign responses with common expectation x given its latent state. Unknown iid task law. Estimate μ=E x² in expected absolute loss. Given N tasks and at most two observed trials on each, arbitrary feedback and interleaving, the minimax error is within universal factors of

    T(η) = max t with P,Q∈K, diag P=1, diag Q=1−t,
           |P_ij−Q_ij−t|≤η for i≠j,    η=1/√N.

A nonadaptive randomized pair schedule matches the order. A disjoint pair gives T=η. One common source gives T=1.

## Design

Lagrange duality gives the infimum of

    ∑ d_i + η ∑_{i≠j}|H_ij|

over symmetric H with entries summing to one and 0⪯H[R]⪯diag(d[R]) for each R. Indeed pair the matrix equality P−Q=tJ+E with H and maximize over the off-diagonal error box. The PSD block inequalities are exactly the constraints on the two cone variables. The dual admits strict feasibility using normalized identity, sufficiently large diagonal prices and strict slack variables for absolute values. For η>0 sublevels are compact. This is a noise-penalized version of F516.

The expectation of YᵀHY differs from μ by between zero and (1−μ)∑d_i via the conditional covariance decomposition. The diagonal contribution is known. Sample one ordered off-diagonal pair in proportion to absolute weight and return its sign product times the coefficient sign and total off-diagonal absolute mass. Skip this part at zero mass. The standard deviation of the average is at most η times that mass. Add the trace and subtract half the diagonal price sum. The absolute risk is bounded by T(η).

## Converse

Take maximizing P,Q and α=1/8. Use centered Gaussian sources as in F516 with covariance αP+(1−α)I, threshold at zero. This population has x=0. The other uses residual covariance αQ+(1−α)I and common latent shift of variance αt, hence target 2 arcsin(αt)/π≥2αt/π. The total Gaussian variances are one with off-diagonal entries ≤α in magnitude. Their pair correlations after signs differ by at most αη by the arcsine formula and derivative bound on this interval.

The first observation on any task is fair under either population. Conditional on its value, a second distinct sign has mean that value times the pair correlation. Adaptive selection cannot alter the conditional law at fixed history since actions are functions of previous observations and independent seeds. Each such observation costs at most (αη)²/(1−α²) KL by chi-square. Repeats cost zero. Summing gives KL≤1/63 and testing gives the required risk. Sol independently verified the principle with a different signed rounding construction.

## Check

For all k-subsets of n trials, 2≤k≤n, T=min(1,(k+(n−1)η)/n). For the dual use H=J/n² and d_i=k/n² or the normalized identity. For primal P average constant positive unit-diagonal blocks on k-subsets rescaled to total diagonal one. For Q use within-block equicorrelation −1/(k−1) rescaled to diagonal 1−t. Off-diagonal values are (k−1)/(n−1) and −(1−t)/(n−1). Python3.13.12 -B offline.py reproduces first.txt, 282240 presummed units per pass, 564480 with replay. Exact feasibility and numerical pair information checks through n=64. At n=16,k=4 the value falls from 1 at one task to 1039/4096 at 65536 tasks.

[Juditsky and Nemirovski](https://arxiv.org/pdf/0908.3108) treat near-optimal affine estimation of linear functionals over convex models. Here trial choice is controlled and local sign laws need not attain the covariance relaxation exactly. A simultaneous thresholded realization establishes comparability. No priority claim. Inference unknown. Next test if two inspections can lose exponentially relative to full observations in product layouts.
