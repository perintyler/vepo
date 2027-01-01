# Underused inputs and the loss in a single cyclic scan

Independent binary marks of arbitrary interior rates p_i under μ. Trial T_i reads X_i and, if marked, scans forward to the next other mark or exhaustion. Let Q be any tilt, D=D(Q||μ), S the sum of transcript divergences and X=S−2D, unweighted. Then

    X ≤ min{ ((√5−1)/2) D, ln 2 + 2 ln(1+√D) }.

Consequently the F144 loss for this family, allowing repetitions of a fixed circle per trial, is at most (3+√5)/4 ≈ 1.3091. The leading coefficient of ln D in the additive bound for a single circle is sharp. This limit concerns the single-circle divergences. Repeating a fixed violating instance independently in disjoint circles can have linear excess.

## Removing the reference product

For arbitrary F143 trees and total load L_j(x) of actual reads, change only the product reference in Σ w_i d(T_i)−C D, where d denotes KL on an observation. The change from product ν to μ is exactly

    Σ_j E_Q [(C−L_j) ln(μ_j(X_j)/ν_j(X_j))].

Each transcript fixes a cylinder so every read contributes once. When C dominates all loads, maximizing over products therefore chooses each marginal proportional to Q_j times E_Q[C−L_j | X_j], with zeros by limits and any marginal allowed for zero total mass. This eliminates a nuisance parameter even for adaptive trees.

For the circle let q_j be Q marginals, ν their product, T=D(Q||ν), B=Σ D(q_j||μ_j), so D=T+B. Use X0 for the excess at ν. Let u_j(b) be the conditional probability under Q of any mark other than j given X_j=b. The realized read count at j is one plus that indicator. Thus X=X0+G with

    G = Σ E_q [(1−u) ln(μ_j/q_j)].

Write H(f)=Σ_j Ent_qj(f_j), where Ent_q(f)=E f ln f−(E f)ln(E f). For any a≥0 the supremum over μ of G−aB is H(1+a−u) by the optimization above. F146 gives X≤B for every reference. Hence X0≤−H(2−u).

Under ν the trial roots have zero divergence. Pool the subsequent queries of coordinate j over all scan histories. Each conditional divergence is against q_j. By convexity the total at j is at least the mass of visits times the divergence of the pooled law, precisely Ent_qj(u_j), since a secondary reader exists exactly when another mark exists and then is unique. Thus

    H(u) ≤ S(ν) = 2T+X0,    H(u)+H(2−u) ≤ 2T.

For 0<a≤1 the Jensen gap of (1+a−t)ln(1+a−t) minus that of (2−t)ln(2−t) is bounded by (1−a)/(2a) times the sum of the gaps for t ln t and (2−t)ln(2−t). Indeed the ratio of corresponding second derivative combinations on (0,1) is (1−a)t/[2(1+a−t)], and endpoints follow by continuity. This uses a functional comparison in the spirit of [Sason and Verdú](https://arxiv.org/abs/1508.00335). Consequently

    X ≤ aB + H(1+a−u)−H(2−u) ≤ aB + (1−a)T/a.

Choose a=(√5−1)/2. All arguments extend by continuity from positive Q.

## Large divergence

Write r_i=q_i(1), Q0 for the empty mass and Q_i for singleton probabilities. Sol circle_sharp independently obtained

    G = Q0 ln(μ0/ν0) + Σ Q_i ln(p_i/r_i).

The review derives a limiting ratio of at most 1.25. The stronger result follows by retaining the subtraction for the first mark F from F146, X0≤−d_ν(F). Since F records emptiness, d_ν(F)≥Q0 ln(1/ν0)−ln 2. This pays the first term of G up to ln 2. For the rest, Jensen with unused mass assigned ratio one gives an upper bound

    ln(1+Σ (Q_i/r_i)(p_i−r_i)_+) ≤ ln(1+2√B+B).

Indeed |√p_i−√r_i|² ≤ D(q_i||μ_i) by Jensen applied to the square-root likelihood ratio and −ln z≥1−z. Expand the difference of squares, use Q_i≤r_i, ΣQ_i≤1 and Cauchy–Schwarz. Terms of zero Q_i are omitted.

For Q uniform on singletons, n=λ² and p_i=λ/n, D=−ln λ−(n−1)ln(1−λ/n)∼λ. With z=ln(1−λ/n) one has S=B−(n−1)z and X=ln λ+(n−1)ln(1−1/n)∼ln D. This proves sharp logarithmic growth. It leaves the single-execution indicator problem open.

## Limitation and replay

Zero marginal divergence suffices on this circle. It cannot suffice for general decision trees. Start with F143's fair bits tilted to at most one mark (complement its success bits). The ratio is [3(ln(3/2)·3/4+ln(2)·1/4)]/(2 ln 2)>1 by transcript probabilities. Replace each bit by the parity of d fresh fair bits and lift the tilt by conditioning only on these parities. Read full blocks in each original query. Load, divergences and ratio are unchanged by the uniform fibers, yet all sets of fewer than d bits have unchanged laws.

Run python3.13 -B check.py and python3.13 -B large.py. Numerical checks of intermediate inequalities and asymptotics, plus small parity lifts. See account.md for the revised total charge ≤323400. Costs unknown. No Slot edits. Next bound Boolean events on a single circle.

Saved 43bdf413c975c74ad9d6160768ba48ca28e9fca96d3e14e955688998abf05482, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest bcac789afa7d4e9b5b5891e8c8167d59cae23ef9623d99e873bbaedbc0694ca1.
