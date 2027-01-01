# Extremal faces of a putative exceptional trade

Saved 6622dba79ada3ea114a638927d28c740fd18ee231bb1d6c858f5db50e1e3a0ad, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5e5f2a0bc36a8d981061e75d869519de05088504d9cf562b90be9648601e3c0e.

Continue F326, n=4t+2, k=2t+1, t≥2 even. Let μ have vanishing moments through degree k with no negative support between comparable positives. Positive ranks range from k−t to k+t. A positive at the lowest rank forces positive supersets of the highest rank whose total mass is at least

    binom(2t−1,t−1) (L−k+t)/(L−k−t)

times the original mass, where L≥k+t+1 bounds the maximum negative rank. The reflected statement holds for positive subsets at the bottom. The unconditional L=n gives factor (3t+1)/(t+1) times the binomial coefficient. This is a necessary condition, and the prediction that such trades are impossible remains unresolved.

Proof. On the cone above the chosen positive, remaining moments vanish through t. Test with p(w)=(L−w)∏_(j=1..t−1)(w−k−j) on the rank w. It is nonpositive at every positive rank except the top, and nonnegative at all allowed negative ranks in the cone, from k+1 through L. Comparing −p(k−t) and p(k+t) gives the factor. The first proposed factor used L=k+t+1 regardless of support. This fails beyond that rank. The first algebra test missed the sign condition. CORRECTION.md records the narrower interpretation and signs.py checks the actual signs.

For a comparable extremal pair x⊂y the interval [x,y] has k−1 free coordinates. Sum μ over these free coordinates for each assignment on the k+1 remaining ones. Every proper moment of this projection is zero, so every projected value equals the positive interval mass times the parity sign of the distance to the assignment defining that interval. More generally, after multiplying by a degree-d monomial of the free bits before summation, the projected values times this parity sign are a degree ≤d polynomial on exterior assignments. This is Fourier complementation of the moment constraints. Sol radius327 verified it independently.

## Ten checks

Assume in addition no negative masses at ranks 0,1,9,10. By reversal choose a positive seven-set y of maximal individual mass across both extreme layers. The factor is then 15, giving ≥15 positive triples within y. A negative four-set in y excludes its four triples from positive support by convexity. The union of all such triple shadows therefore has size at most 20. Each vertex of y occurs in some negative four-set. Indeed restrict to subsets of y, retaining two vanishing moment levels. Test the indicator of containing this vertex times (rank−3). Positive masses and negative masses through rank three contribute nonnegatively, with a strict positive term at y. Only a negative four-set can offset it.

Exhaustive isomorphism reduction leaves 1335 families covering the seven vertices and satisfying the shadow bound. Enumeration adds one four-set at a time, rejects excessive shadows and canonically orders vertices by degree and multisets of degrees on incident edges, trying all tie permutations. These are necessary support patterns. No feasibility inference follows from survival. Without the extra tail restriction the factor at ten is seven and this list is incomplete.

Python3.13 -B offline.py and signs.py in this directory reproduce first.txt and second.txt. First-pass structural units 126642+81650, reserve one replay each under 1300000. Inference unknown. Next seek a stronger obstruction using joint marginal identities without presupposing narrow tails.
