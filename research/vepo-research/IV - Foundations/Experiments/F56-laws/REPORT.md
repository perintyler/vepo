# Three prices for correcting alias multiplicity

Take n menus {a,aa} on either side of b, conditioned on n long choices. Text j has its marker at offset n+j, j=0,…,n. Probe a fixed binary tree of unary byte predicates for ordered path and label. Each wave probe once in each exposed unexplored subtree, exposing all off-path siblings. This uses one call per reachable leaf. Draw independently from one fixed positive law restricted to each pending subtree, updating mixture weights by conditioning.

Independent positive site odds before conditioning give mass proportional to e_j(left) e_(n−j)(right), e elementary symmetric. Allow r-component mixtures of such conditional laws.

* Optimum worst expected waves Θ(log(n+1)+n/r²). Logarithmic waves first become possible at order √(n/log(n+1)) components.
* For any fixed TV tolerance strictly between 0 and 1, approximating uniform needs and admits order √n components.
* Exact uniform for constant odds within each side needs precisely floor(n/2)+1 components. Exact heterogeneous odds remain open.

These are policy restrictions. A uniform integer in [0,n] solves this particular family directly.

## Completion

Write H=Σ x_i/S_i with masses sorted descending and S_i their inclusive suffix sums. Each nonconstant marker test splits off one singleton. Peeling in order x gives mean wave H for the default leaf. Each split delays a fixed target by one wave with probability equal to conditional sibling mass. An inherited probe conditional on the branch is distributed correctly, as is a fresh probe. Induction makes delays independent along each path. The comb completes between the default wave and one wave later. Grouping remaining atoms only reduces the sum. For a≥b with residual s placing a before b gains (a−b)ab/[(s+a+b)(s+a)(s+b)]. Thus worst mean completion lies in [H,H+1].

For general trees each path's mean delay is at most H−1. Refine each sibling into sequential individual peels, decreasing denominators. Peel all but one final atom, then sort. Exponential moments at 1 and bounding the maximum by a sum give mean completion ≤1+log(n+1)+(e−1)(H−1). H dominates the harmonic sum since each largest remaining mass is at least average.

Inserting q into the sorted list cannot decrease H. Reduction at a preceding x with original tail S is qx/[S(S+q)] ≤ q/(S−x+q)−q/(S+q), telescoping to at most the new term.

## Geometry

By Newton's inequalities e_j/binom(n,j) is log concave. See [Ren, eq. 1.1](https://arxiv.org/pdf/2501.07613). Each component divided by binom(n,j)² is log concave. Consecutive log ratios fall by ≥c/n from the binomial factor. At distance L from a mode each further outward step shrinks mass by a factor ≥exp(cL/n). For one component pick the longer side of the mode. Testing markers toward that endpoint leaves an outer quarter with geometric tails of fixed ratio below one, giving linear waves even for one of two opposed orders.

For r≤n/8 remove indices within distance strictly less than L=floor(n/(4r)) of each mode. At least n/2 remain. On each side of each component start at its first retained point of total mixed mass ≤t. Its weighted component mass is ≤t there. Summing outward gives at most t/(1−exp(−cL/n)) on that side. Total retained mass at mixed values ≤t is O(r²)t. Every retained sorted hazard is Ω(1/r²). Insertion transfers the bound on the sum to the original list. For larger r use the harmonic bound.

For r≤n use equal weights on normalized squared binomial probabilities B_j(p)², B_j=binom(n,j)p^j(1−p)^(n−j). Left odds (p/(1−p))² and unit right odds realize these. Set p=sin² v at r midpoint angles in [0,π/2]. For x=j/n=sin² u choose the nearest v. Distance is ≤π/(4r) and no larger than either endpoint distance of v. Hence |x−p|≤C√(p(1−p))/r by the derivative. Bernoulli relative entropy D(x||p)≤(x−p)²/[p(1−p)] by log z≤z−1. Since j is a mode at x, B_j(p)=B_j(x) exp(−nD)≥exp(−Cn/r²)/(n+1). Squaring, normalizing and mixing gives minimum mass ≥exp(−2Cn/r²)/(r(n+1)²), adjusting C. Use H≤1+log(1/min mass) by telescoping −log(1−hazard). Duplicate components for larger r.

## Exact and approximate uniform

Absorb normalizers and scale. Homogeneous exact uniform asks for moments Σ w_i t_i^j=1/binom(n,j)² through n with positive weights and odds ratios. These are moments of the product of two independent variables with density (n+1)/(1+t)^(n+2) on t>0 by the beta integral. Thus for h=floor(n/2)+1 the h by h Hankel matrix and available leading shifted matrices are positive definite by integrating squares. Rank forces ≥h atoms.

For even n extend the shifted h by h matrix by choosing its missing bottom-right moment sufficiently large via Schur complement. With moment inner product on polynomials of degree <h define T by ⟨Tf,g⟩=L(tfg) using this linear functional L. T is positive self-adjoint. T^j 1=t^j for j<h. The spectral measure at 1 realizes moments through 2h−2 by inner products and through 2h−1 by inserting T. Nodes are strictly positive. This is Gaussian quadrature adapted to a missing moment. See [Golub and Welsch](https://csclub.uwaterloo.ca/~pbarfuss/GolubWelsch.pdf).

For any component, moving out L positions from any point at or beyond a mode reduces mass by exp(−Ω(L(L−1)/n)) or more. Sum by translating both tails toward that mode. A union of r windows of radius C√n captures arbitrarily close to all mixture probability yet has uniform mass O(Cr/√n), proving the TV lower bound.

Conversely round angles in the exact mixture to r midpoints. For J from a normalized squared binomial, Var J≤EJ because its size-biased law minus one has decreasing likelihood ratio against J, proportional to (n−j)²/(j+1). Its mean is at most EJ by negative covariance. By symmetry Var J≤n−EJ too. The recurrence E[J²]=[p/(1−p)]² E[(n−J)²] gives EJ≤np for p≤1/2 after subtracting variances. Thus Var J≤n min(p,1−p). The natural parameter 2 log(p/(1−p)) has angular derivative 4/√(p(1−p)). The TV speed is half that times E|J−EJ|, hence ≤2√(2n). Rounding costs O(√n/r) in TV.

## Evidence and limits

Sol proposal_mix independently found geometric mixture, insertion and angular arguments for waves. Lead supplied quadrature and TV arguments. Exact hazard maximization checked on all permutations of three lists, insertion by each deletion, positive Hankel and shifted pivots through n=20. Log space calculations at n=1024 with one, 13 and 32 equal angular components give H 556.018, 20.600 and 9.153 with TV .933, .613 and .292. The separate weighted midpoint proposal from PRED achieved TV .170 but H 21.571 at 32. Finite checks include the variance bound. No numerical quadrature inversion or assertion of stability. Theorem excludes adaptive reweighting. A dominant component with polynomially small uniform admixture already has logarithmic H and can have vanishing prior latent entropy. Support size alone misses this distinction.

Python 3.13.12, deterministic replay python3.13 -B verify.py. Charged 133308 of 190000 including reserve. EVIDENCE.sha256 digest 371810a9fd137ca244112c54df395aabc7ca44daec1015061da0243dc46e2e93. No source change, timings or model cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 37f2a34cb6413b75a35116cfd085634ff2a8e87b272d5bf9d427bd247926665f, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next question is whether the power of r persists when several separators couple the counts and a byte test cannot select a single text.
