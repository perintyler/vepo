# A certified improvement by analytic disks

Saved aadb80eeffb72cdc66c514d5c9d07d6bea2d91351a06f77c46efb64548e7c79c, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 3a3295fa78359f4b2f53e0692db7ba7b6a176e4a3293ae95c11b6a9919953f3d.

In F525 with ρ=1/3 the limiting error base lies in [1/(3·0.978), 0.352094], improving the lower end from exp(.001)/3 to above 0.34083. This concerns two observations per task and 9^d tasks. The upper endpoint comes from F525. The lower proof generalizes the circle method.

Let f be real of degree at most d with f(1)=1. Put R=max(3^d C(f), M(f)). For complex polynomials a,b with constant coefficients one, apply the subharmonic mean inequality to the polynomial a^d f(b/a) evaluated at the center of the unit disk. This is homogeneous substitution without any division at a zero. F525 bounds its modulus by R times the d-th power of

    min(max(|a|,|b|), (|7b−3a|+|7b+a|)/12).

Consequently 1≤R times the d-th power of the geometric mean of this envelope on the unit circle. Compare the general analytic disk machinery for [weighted homogeneous extremal functions](https://arxiv.org/pdf/1501.07736). Only the elementary Jensen direction is used here. Sol suggested disk automorphisms and controlled midpoint errors. Searching paired analytic polynomials allows more general curves.

Take the following coefficient lists in ascending order divided by 1000.

    a   1000  −974  −51  −53  −273  −2  148
    b   1000  −261   25  −73  −207   0  117

The geometric mean is strictly less than 978/1000. By conjugation use 8192 equal arcs on the upper half. For each required integer polynomial P=∑v_j z^j bound the magnitude squared at the midpoint via

    ∑ v_j² + 2∑_{k>0} cos(kθ) ∑_j v_j v_{j+k}.

The dyadic angle cosines are enclosed by reflection, half-angle recursion and outward-rounded integer square roots on scale 10^20. Round the magnitude upward. For the whole arc add ∑ j|v_j| times 11/(7·8192), above the half-angle length. Combine the four upper bounds monotonically, multiply across arcs and compare integers. This proves the bound without relying on floating logarithms or optimization success.

Python3.13.12 -B scan.py and search.py give the two exploratory outputs and offline.py gives the rigorous first.txt. Combined presums 152064+110592+327680 per pass, 1180672 including replay. Exploratory floating search selected the disk but is unnecessary to the inequality. The proof preserves exponential scale and makes no claim of disk optimality. Inference unknown. Next ask how many extra inspections can actually improve the exponential upper bound.
