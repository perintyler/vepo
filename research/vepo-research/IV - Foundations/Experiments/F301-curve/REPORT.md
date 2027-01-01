# Exponentially many batches can each be the unique best probability pair

On a read-once tree of bounded fan-in monotone gates, F300 retains an upper hull of two probabilities for each budget. Convex pruning can have an exponential frontier, even with rational priors of polynomial description length. The objective here is any positive linear weighting of the forced-true and forced-false probabilities, as induced by an outside context. The [influence diagram covering method](https://people.idsia.ch/~zaffalon/papers/2012uai-idApprox.pdf) motivates comparing with a trimmed set.

## Construction

AND together m disjoint gates. Each is one primitive monotone four-input gate computing AB ∨ AC ∨ BD ∨ AD. Letters within this expression are the four inputs of the single gate, so this does not assert a read-once binary AND/OR formula. For a rational s between 9/10 and one, let p_C=1/2, p_B=p_D=s/2 and p_A=(s²−s/2)/(1−s/2). All probabilities are strictly between zero and one. Let c=p_A/2.

Observe two inputs. AC gives (T,F)=(c,0), because BD can still succeed. AB or AD gives (cs,1−s²) because observing both zeros rules out every pair and (1−p_A)(1−s/2)=1−s². BD gives (s²/4,0) dominated by AC. The other selections give (0,0).

At budget 2m, a positive T requires exactly two per gate. Thus every candidate with T>0 is weakly dominated by a point

    (C x, 1−x²),     C=Π_i c_i,     x=Π_{i∈S} s_i.

For the score (2x/C)T+F the point associated with x attains 1+x². Every other curve point y loses (x−y)². Any allocation with T=0 scores at most one. Distinct products therefore give distinct exposed points. The actual batches need not be unique since AB and AD tie. Sol curve301 independently checked the alternatives and the tangent bound.

Take s_i=1−δ 2^i for 0≤i<m and δ=1/(16·4^m). For u equal to the sum of the omitted fractions δ 2^i in the product expansion, the product is between 1−u and 1−u+u²/2 by the first two inclusion-exclusion bounds on a union of independent events. Here u²/2<δ/8. All 2^m subset sums differ by at least δ, so all products differ. The input bit length is O(m²). Exact upper hull storage is exponential in the number of bits to be inspected, while the margins may be exponentially small.

## Controls

Run python3.13 -B check.py. Rational probability checks on all local choices. Direct global subsets through m=4. All products and tested tangent scores through m=12. A single final-stage geometric trim with ratio 1.01 retained two of 4096 points at m=12, yielding a minimum score ratio above 0.99999999 on these tangent tests. This last result reflects close product spacing, with no claim about arbitrary contexts. 42628 units. Inference unknown. Saved 20ffd1dec5291017ce9c4dd290c67da9d32d3cc65519053f653b38244d393e29, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest ad78a9beb88b595a2774bb438d97c8721dbf17bb291779884ba652c90ca7eaf7.

Next determine complexity for an unweighted whole-root decision probability. Exponential representation of intermediate possibilities alone cannot prove hardness.
