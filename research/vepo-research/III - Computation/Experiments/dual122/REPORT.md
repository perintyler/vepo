# A duality between failed batches and wasted revision probes

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Two deterministic first-observation problems with stable unknown reports and gates. Let H(d,k,x) be the largest number of unknown paths whose reports attempt115 can gather with d possible failures, k+1 successful calls and x excess logical attempts. Write W(d,k,x) for homogeneous121 capacity at y=d+1 further required savings with spare budget k and tolerance x, before observing activity. Write U for the corresponding known-active capacity. For d≥1,

    U = H−1,     U ≤ W ≤ H.

Let s=floor(x/d)+1. The sharp uniform bounds are

    x+1+ks ≤ H ≤ x+1+ks+min(x,d−1).

In particular all three capacities eventually gain exactly s per additional spare call. Their residuals after subtracting ks are nondecreasing and stabilize by k=d(d−1)/2. This is an integer effect. At fixed d,k and x growing, H=(1+k/d)x+O_{d,k}(1). At fixed d,x and k growing one must retain the floor in s.

## Inversion

By simulating healthy dummies, a feasible instance size for a given attempt bound implies all smaller sizes are feasible. Invert the attempt115 recurrence on the first batch size q. For k,d positive,

    H(d,k,x) = max over 1≤q≤x+1 of
        q + min(H(d,k−1,x), H(d−1,k,x+1−q)).

At d=0 capacity is infinite. For d≥1 at k=0 it is x+1. The known-active recursion is identical with boundary x at k=0. The d=0,k=0 corner never enters this induction. Translation through maximum and minimum propagates exactly one unit of difference. The untested recursion has first child W, second child U and k=0 boundary x+1, proving the sandwich. The roles of a loss in the first game and a productive vector in the second coincide. Sol independently derived the one-unit bound and eventual affine slopes.

## Uniform bounds

For d=1 each step adds x+1. For larger d the choice q=s gives second child slope s'≥s. Substitution and induction on d+k give the lower bound. For the upper bound q≤s uses the first child. For q>s, x'=x+1−q has s'=floor(x'/(d−1))+1≤s. Then

    q + H(d−1,k,x') ≤ x+2+ks+min(x',d−2)
                       ≤ x+1+ks+min(x,d−1).

At x mod d = d−1 the upper offset d−1 for H is attained eventually. Choose q=s+1, so the child's residue is d−2 with slope s. By induction once the child reaches its upper bound, this option raises the offset at least one toward that bound on every step. Lower equality holds at x=0.

## Explicit stabilization

For any capacity write R(k)=capacity−x−ks. H and W start at one, U at zero. Each future residual is confined to an integer interval of width ≤d−1. For fixed k,d each capacity grows by at least one per unit of x. Increase the previous maximizing batch q by one. Its second child is unchanged and its first child is relaxed. This establishes the claim inductively including W.

For d≥2 subtract x+ks from the update. At q=s+t the first term is R(k−1)+t. The second term F_t(k) is one plus the second child's residual at x'=x+1−q plus k(s'−s). It is nonincreasing in t by the unit growth in x. At t=0 it is nondecreasing in k by induction on d since s'≥s. Initially F_0(1)≥R(0). Therefore R(k−1)≤F_0(k) persists. Negative t cannot improve the old value, nonnegative t cannot exceed F_0(k), and t=0 attains the old value. Hence R is nondecreasing.

For t>0 all child slopes are ≤s. At k≥d−1 smaller slopes give F_t(k)≤0. Equal-slope terms are constant once the children stabilize. Starting at k=max(d−1,(d−1)(d−2)/2), therefore, each step either increases R or leaves it fixed forever. At most d−1 increases remain, giving the stated bound. These recursions, including the unreachable corner and monotone residual, are Lean candidates.

## Evidence

Python 3.13.12. Run python3.13 -B test.py, diffs.py and check.py individually. The last was run twice. 14688 checks per final run over d=1..9, x=0..15, k=0..50 and both vector states, 183600 capacity transitions. Includes equality to H−1, sandwich, bounds, growth, stabilization and sharp residue. No Vepo runs. The correspondence uses the same promises as attempt115 and homogeneous121. No distributional or practical speed conclusion.
Evidence manifest SHA-256 c4792438a16c92648a7186e536227a0f77da48c0313869aa114d7568e00d7a33.
