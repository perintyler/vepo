# Signed local eigenvalues strictly beat the typical-window exponent

Saved aadb80eeffb72cdc66c514d5c9d07d6bea2d91351a06f77c46efb64548e7c79c, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 3d2ed1ca97ca601dce37ba9f160816f8de79e21461aba98f1fc3f22dbdd96318.

F528 gives the sharp uniform-pair second-moment base under nonnegative u bounded by one with mass at least half. The same exponent lower bound holds for any fixed upper bound and fixed positive mass. Removing nonnegativity allows the root second moment to have upper exponential base 1.183, strictly below 1.184814. In particular at 9^d tasks full-order risk O(3^−d) is achievable with O(1.184^d) inspections per task. The constant factor is unspecified. This is a strict separation inside one class of designs.

## Witness

Let d=6m. In the notation of F528 define u by

    ∑ binom(d,k) u_k t^k = V(t)^m,
    V(2z) = 729 z^4 [1 + (q−8q²)/200],   q=z+1/z−2.

This polynomial extends through z=0. Thus L=3^d. Two verified inequalities for all complex z are

    |V(2z)| ≤ (1+2|z|)^6,
    |V(2z)| ≤ 729 (1.183)^6 ((8|z|²−2 Re z+1)/7)^3.

In the first equality requires z=1. Sol independently proposed the same perturbation family.

The u_k are uniformly bounded. Use Cauchy's integral for t of radius k/(d−k). The ratio of (1+|t|)^d to binom(d,k)|t|^k is O(√d) by the binomial mode estimate. Away from t=2 the first inequality has uniform strict gap on the compactified plane. In particular the endpoint coefficients pose no issue. Near t=2 the log modulus at a fixed radius falls at least cθ² from its value at angle zero. Indeed at radius 2 the bracket is 1−θ²/200+O(θ⁴) and the angular second derivative is continuous and strictly negative in a neighborhood, with first derivative zero on the real axis. Thus the angular integral gains O(1/√m). The uniform bound follows. By the F517 block principle the global operator norm of the unnormalized grid matrix divided by 8^d is O(3^d). Hence the one-shared-position contribution to variance remains bounded even though termwise positivity is gone.

## Second moment

Write U for the symmetric tensor with entries u_k. The F528 energy is ||(G^{1/2})^{⊗d} U||². For any complex symmetric binary tensor W the squared norm is at most (d+1) times the maximum squared magnitude of its homogeneous polynomial on the complex unit sphere. Indeed evaluate at (√s exp(iθ),√(1−s)) with uniform s∈[0,1] and uniform θ. Orthogonality and the beta integral give exactly ||W||²/(d+1). Compare [work relating homogeneous forms and the Bombieri norm](https://people.sissa.it/~agrachev/agrachev_files/chebyshev.pdf). The complex average here is elementary.

After the change by G^{1/2} the squared length for test direction (t,1) is (8|t|²−4 Re t+4)/28 in the inverse metric. Substitute t=2z in the second inequality. The root energy divided by L is at most √(d+1) (1.183)^d. Apply F528's pair sampling argument. For intermediate d append at most five full tensor coordinates, changing costs by bounded factors.

## Integer certificate

Python3.13.12 -B offline.py reproduces first.txt, 140200 charged per pass, 280400 including replay. Includes allowance for an exploratory grid of 20200 points to choose constants. Square the inequalities with r=|z| and x=cos θ. Multiply out 200 z^4 times the bracket with coefficients −8,33,150,33,−8 in degrees 2 through 6. Use the cosine recurrence to obtain the squared magnitude. Transform both residuals to Bernstein control nets in r/(1+r) and (x+1)/2. The code scales both dimensions by common positive factors and subdivides at halves by exact averaging with powers of two cleared. Nonnegative coefficients certify the whole cell. Positive corners ensure strictness except at the designated corner, whose adjacent angular coefficient is positive. Both checks finish after 18 nodes in total. Inference unknown. Next implement finite energy and bias certificates for competing signed schedules.
