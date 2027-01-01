# Put wider waves first asymptotically, with finite reversals

Saved 66b4bcda957573143e99c7c797dc681fef42260ab61777100a2c73c9a967da24, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence fba61df018c1b11a7093f9800ff4ee3d108bccd509c2d04dfba5b7239d29678a. F402 abstract capacity before geometric truncation. Fix a finite positive width sequence q_1,...,q_R in chronological order and common digit budget L→∞. Put r_q=1/(q+1), B_q=(q+1)/(q!)^(1/q). The log capacity is asymptotic up to o(1) additive error to applying, starting at x=0 and going backward,

    x ↦ r_q x + (1−r_q) log(L B_q).

So the product of (1+q) determines the exponent of L and chronological order changes its multiplier. Compare the [bounded test size literature](https://www.sciencedirect.com/science/article/pii/S0166218X19304974) and F400's constant-factor product threshold. Realization by split experiments requires enough geometric room for the catalog, for example by scaling radius and noise down together.

## Proof

Whenever L/C tends to infinity, F402's last full degree satisfies t~((q+1)! L/C)^(1/(q+1)) by the binomial inequalities. The partial layer contributes a vanishing relative fraction. Hence capacity is asymptotic to C t^q/q!, giving the displayed affine update. Every fixed finite suffix has L exponent strictly below one by induction, validating the assumption.

B_q is strictly increasing. For uniform I on 1..q form J by increasing I by one with probability I/(q+1). Then J is uniform on 1..q+1, and E[J/(q+2)|I]=I/(q+1). Strict convexity of negative log proves the claim on taking expectations. Swapping adjacent widths a>b to put a earlier increases the leading log constant by (1−r_a)(1−r_b) log(B_a/B_b) times the product of r values of earlier rounds. Sol order404 confirmed both steps. Among finitely many schedules with fixed work and positive round count the exponent is maximized by balanced widths by the two-factor product inequality, and breaking ties favors wider rounds first.

## Finite reversal

L=9, widths (2,1) give 1→4→17 in backward order. Widths (1,2) give 1→9→18. Thus even the exact ordering among balanced widths can reverse. These counts hold with h=1/40 and δ=h/40. F403's budget two case favors wider first. For all pairs a>b through width twelve and L=1..400, a larger first round loses in 10 cases at C=1, 10 at C=2 and 6 at C=5. The measurement does not establish a uniform finite threshold or bound reversal size.

Run offline.py with saved research/foundations on PYTHONPATH using Python3.13.12 -B -P. It calls the saved integer recurrence before geometric truncation. 633840 capacity steps with replay. Inference unknown. Next ask if reversals disappear in the continuous layer relaxation or persist for large continuation catalogs.
