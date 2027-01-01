# Three feedback schedules cannot reach the critical horizon

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Common path order, p unknown binary statuses, each deterministic policy allowed m errors in each direction. A single advance message selects one of three policies. This is the separately constrained version of [adaptive covering](https://arxiv.org/abs/0909.0029) in critical131. With m≥1 its maximum guaranteed length T satisfies

    floor(7m/2)+2 ≤ T ≤ 4m+2−ceil(m/3).

The lower bound is triple133. Thus at p=4m three policies fail for all m≥7. The earlier finite decisions also exclude 5 and 6. One may extend a failing word to any greater length. This does not yet settle the exact coefficient or the case of four policies.

## Accounting lemma

The adversary chooses one of two outcomes x,y. Each live policy exposes one of the two counters to a charge and the adversary chooses which group receives it. Work until the first death at round l. Write U for unanimous charges, R for single-policy charges, i for a dying policy, M for its missed charges. Total charges are 2l+U−R. The other two policies have total remaining capacity 4m−l−U+R−M including negative counters on simultaneous deaths. Let q be the larger of the two directional minima of their remaining capacities. It is nonnegative because only one direction is charged on the last move. By survivors132 the absolute horizon is at most

    4m+1 − (M+U−R+q).

If one other dies, its remaining counters are −1 and z≥q and the pair expression still dominates the survivor's capacity. If both die the expression dominates −1. It therefore suffices to make the parenthesis at least g−1, where g=ceil(m/3).

## Strategy

Initially charge the majority (at least two). Whenever either outcome first reaches t=m+1−g occurrences, inspect charges of that type. If some policy B has fewer than g such charges, switch immediately, naming that outcome y and the other x. Otherwise continue with the majority, still checking the other direction when it first reaches t. On a switch, charge x whenever B exposes x and otherwise charge the majority. After the first death apply the pair adversary. All decisions use only simulated policy choices and counters.

Without a switch, R=0. If some type has occurred less than t times on death, q≥m−t+1. Otherwise every policy has at least g charges of each type. For one type let d be charges to i, e the larger count on the other two, f the smaller, and M₀,U₀ the missed and unanimous charges for this type. Then

    d+e+f = 2(d+M₀)+U₀,   f ≤ 1+q+2M₀+U₀

since d≤m+1 and e≥m−q. Sum over the two types and use f≥g in each. This gives M+U+q≥g−1. Both types are essential because the missed charges appear twice.

## After switching

Denote the prefix counts by X,t and policy i's prefix charges by x_i,y_i. Let b<g be B's prefix y charges. Write M₀,M₁ for i's prefix and later misses. Thus M₀=X−x_i+t−y_i. Every single charge is x on B alone. Every later y charges B and at least one other.

If B dies first, each other policy received at most X+(m+1−x_B−R)+M₁ x charges. These come from the prefix, shared x attacks on B, or x attacks missing B. Therefore q≥x_B+R−X−1−M₁. The parenthesis is at least t−b−1.

If a different policy i dies, M₁≥R. The third policy received at most t+(M₁−R)+U charges of y, because a post-switch y hitting it either misses i or charges all three. B received at most b+(m+1−y_i)+(M₁−R) y charges. Consequently

    q ≥ min(m−t, y_i−b−1) − (M₁−R) − U.

Adding M+U−R and using M₀≥t−y_i gives at least min(m−t,t−b−1). In both cases m−t=g−1 and t−b−1≥g−1 since m≥3g−2. This completes the proof. The accounting lemma and split are finite induction candidates for Lean.

## Controls

Sol's unconditional direction switch after m steps can leave 4m on balanced prefixes. Pure majority also fails. For the first 2m steps let the same two policies share the majority for m occurrences of each direction. Then charge x with one of those two and the untouched third. The two survivors have (0,0) and (m−1,m), hence 2m more steps by the pair theorem. Pure majority thus allows 4m+1.

Run nice -n 15 python3.13 -B third.py with Python 3.13.12. It maximizes over all eight splits at each reached triple under this adversary, switching to exact pair horizons on death. For m=1 through 8, horizons 5,9,13,16,20,24,27,31 in 121,436 states and 483,192 split choices. Earlier test.py used a weaker threshold and checked one direction after both crossed. The attempted stronger single-direction test second.py failed at m=7, allowing 28 instead of 27. Keeping the second check yields the bound. Next determine whether the threshold loss can be eliminated or four policies can reach the critical line indefinitely.
Evidence manifest SHA-256 e33c64f35311fe39e1d71554633fb06b9649d87ecf01c577d2e4d6d77efb9988.
