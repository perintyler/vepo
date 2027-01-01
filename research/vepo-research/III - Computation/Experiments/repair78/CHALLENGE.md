2026-12-19T14:48:49Z
# Independent paper challenge

Inference cost unknown. This review used the registered plan and orbit77 report. No experiments were run.

## Radius and what the verifier certifies

For each fixed coordinate direction, partition the 32 indices into 16 disjoint pairs. At most (t) pairs touch a corrupted row, so the true direction receives at least (16-t) votes. For (tle 7) this is a strict majority. Subtracting the recovered linear map then leaves at least (32-t) equal offsets. Exact recounting of the residual is the certificate. Two distinct affine maps differ on at least 16 rows, since their nonzero affine difference has an empty zero set or an affine zero set of size at most 16. Any candidate with at most seven residuals is therefore the unique nearest affine map, regardless of how it was found. To certify the full-rank representation, check rank separately. A closer rank-deficient candidate still cannot be replaced by a certified full-rank map within seven.

The distance bound is tight even among rank-five maps. Take (F(x)=sum_{i=1}^5 x_i u_i), with the (u_i) independent, and (G(x)=F(x)+x_1 v), with (v) outside their span. The maps agree on (x_1=0) and both have rank five. On any eight rows in (x_1=1), replace (F) by (G). The two references each have eight residuals, and no reference has fewer by the distance bound. Exact evaluation with residual overwrites can still succeed using either. An answer-vector check certifies evaluation, while the residual count and the distance argument certify recovery.

## Failure control with a unique nearest reference at eight errors

Keep (F) and (v). Let (S={0,e_2,e_3,e_4,e_5,e_1+e_2+e_3,e_2+e_4,e_2+e_5}) in the five-dimensional index space. Add (v) to (F(x)) exactly on (S). These eight errors hit eight distinct (e_1)-pairs, producing an 8–8 tie between (u_1) and (u_1+v). Yet (F) is the unique nearest affine map. If another map had at most eight residuals, equality in the distance bound and triangle inequality would force its 16-row disagreement set with (F) to contain (S). Every disagreement set of size 16 is an affine hyperplane, but (S) spans the full affine space. A strict-majority decoder should reject this instance even though nearest-reference recovery is possible. This distinguishes decoder failure, ambiguity, and exact repaired evaluation. Neither a tie nor an exact residual count of eight alone decides uniqueness.

## Affine origin, accounting, and corners

With (F(x)=a+Lx), choose a complement (W) to (operatorname{im} L). Decompose (m=w+Lq) and store (T_w(x)=h(a+w+Lx)), where (h) is the scalar observer. Then the baseline at branch (x) is (T_w(x+q)). This convention compiles (a) into the payload. A universal table with (a=0) instead decomposes (m+a) and must charge the encoded offset and its use. Charge the actual selector and direction-dependent permutation representation, plus rank/recovery work and residual positions and values. Storing absolute observed assignments permits overwrites at the original branch indices after the permutation, with values (h(m+y_x)). Applying the overwrite to a permuted index or omitting (a) from both the payload and routing should each fail a directed case. Dense direct lookup and bit-sliced computation have different storage baselines. Report savings against dense lookup separately from operations and metadata used by bit slicing.

Include a nonzero offset with both complement and image components, zero repairs, and a control with a repeated assignment between a repaired and an unrepaired index. Output order must survive duplicate values. Include a rank-deficient exact affine instance with zero residuals. Rank (r<5) gives (2^{12-r}) physical cosets and nonunique index lifts, so it cannot silently use the 128-row full-rank accounting. Finally, even a successful certificate establishes closeness to observations under the row model. An unrestricted corruption history can produce the same observations from a different reference.
