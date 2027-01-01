# A determinant for the capacity of a record layout

Saved 00b75af7cd6dc83498b1a1bf58e5bf67cbe6390648ebd51aedd1d76d65b03c09, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e9499513fb8c7f2399358740217b4adbbe04ab163eb137ae03d9f5f54ade216c. Place k groups of D sites each, D≥2. Each site requires its group counter and one parity record for an exclusive write. An edge of the simple forest G on groups shares one record between two slots, one at each endpoint, using distinct slots per incident edge. All other records are private. The degree bound is D. The parity read footprint is kD−e for e edges. The generating polynomial Z_G(z) counting feasible single-wave site sets by cardinality equals

    det(I + z(DI − A_G)) = Σ_j (−1)^j m_j(G) z^(2j) (1+Dz)^(k−2j),

where A is adjacency and m_j counts j-edge matchings. At fixed k,e the disjoint union of k−e paths whose orders differ by at most one simultaneously maximizes every coefficient. If D≥e a star with isolates minimizes every coefficient. These statements concern abstract layouts. They do not promise that every such forest embeds in the F420 graph or fits the native budget.

## Proof

Before excluding shared parity conflicts a group contributes 1+Dz. In inclusion-exclusion, simultaneous violations force a matching on G because one group cannot select two slots. Each matching edge fixes two slots. The determinant expansion on a forest has only fixed points and disjoint transpositions, giving the same expression. In particular every induced subforest with inherited capacity D has nonnegative coefficients. The first Bonferroni lower bound is attained by the star, since two violations are impossible there.

Write P_j for Z on a j-site path of groups with P_0=1, P_1=x=1+Dz, P_j=xP_(j−1)−z²P_(j−2). In a branching component rooted at a leaf take a deepest branch v. It has two pendant arms of positive orders a,b beyond v. Let H be the remaining forest after removing these arms. Concatenate them to one arm of length a+b from v. Expanding by the matching edge at v and using the path recurrence gives the new polynomial minus the old as

    z² P_(a−1) P_(b−1) (x Z_(H−v) − Z_H)
    = z⁴ P_(a−1) P_(b−1) Σ_(u adjacent to v in H) Z_(H−u−v).

For example, the left side follows by substituting P_(a+b)=P_a P_b−z² P_(a−1)P_(b−1) in the new expansion. All coefficients are nonnegative. Total excess degree above two decreases. After reaching paths, for a≤b−2 the recurrence gives

    P_(a+1) P_(b−1) − P_a P_b = z^(2a+2) P_(b−a−2).

This proves balancing by repeated improvement. At full cardinality each nontrivial improvement is strict since DI−A is positive definite on finite forests with D≥2 and maximum degree ≤D. Its quadratic form is the sum of squared edge differences plus the slack-weighted squares, with slack at some vertex of each component.

The proof is a specialization of [Csikvári's tree shifts](https://csikvarip.web.elte.hu/csikvarin2002uj.pdf) and [companion polynomial work](https://doi.org/10.1002/jgt.21693) to the shifted adjacency polynomial, followed by balancing components at a fixed read footprint. Sol forest447 independently supplied the pendant-arm argument. The same degree sequence alone fails. At D=2, paths of orders 3+3 and 2+4 agree through size five yet admit 16 and 15 simultaneous sets of size six respectively.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Forests through seven vertices by adding an isolate or attaching one leaf at each step, covering every isomorphism type with repetitions. Tested D=2 and max(2,e) with valid degrees. Four direct slot enumerations check the polynomial, including the same-degree control. 541370 charged units including replay. Inference unknown. Next determine whether a permissive decoder can admit cycles and increase savings beyond forests.
