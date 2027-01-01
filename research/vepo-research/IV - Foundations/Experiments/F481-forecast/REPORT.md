# A placement-specific price for predictive intelligence

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 57939ee2ebd0d144c5a85f21337b1e7d277d8fbef3d3b3e7ccfa47bf0f80847a. At a known later position a correction to s=1,2,3 designated files from one triple will occur with probability p. Choose the fixed layout before seeing whether the correction materializes. Satisfy the simultaneous-write constraint in both cases and minimize expected sum of conditional worst-case verification reads. No event identity enters the decoder. As in F479–480 set a,ℓ,c positive summing to one, V=aℓ, U=cℓ, W=ac. Let g=2,4,5 for s=1,2,3 respectively, and q=min(ℓ,1−ℓ)/3 for s<3, zero otherwise.

The exact optimal leading coefficient after counts is

    10/3 + min(gX, gY+q),   X=pU,   Y=V+(1−p)U.

A layout near the first edit pays the first term. Grouping the designated files near the prospective correction pays the second. A hybrid cannot improve this expression.

## Proof

Use the separation of F479 on both histories with identical long and short groups. Treat the possible correction as a dummy event when absent. It duplicates a cut but does not change statuses. To avoid any assumption about the cost of a duplicated cut, the lower bound can instead compare the long-part integrals with the actual uniform cut measures in each history. Each normalized gap changes by O(1/n) and there are o(n) long groups. Equivalently couple cuts by dropping the one dummy cut, with mismatch probability O(1/n) times maximum long-part cost o(n). For short parts the total cut price is O(n) and the duplicated cut itself costs O(t), so the same limit holds. Ordinary groups have bounded total span O(n) since at least one scenario has positive fixed probability and inserting one event changes each shortest span by at most one. Use the same exceptional sites regardless of scenario. The combined objective still admits the F479 concave position rounding. Both pure upper bounds use F480 with the same exceptional groups and menu in both worlds.

In the F479 profile search keep the three mixed counts with the correction and the three without it. An H site has ordinary vector I in the latter. After adding s designated groups, price each coordinate separately by F463. This relaxes policy and menu compatibility. first.txt lists all nondominated profiles; the finite stabilization argument is unchanged. The pure profiles lift simultaneously. In particular, omitting a correction in the moved layout causes disagreements for either singleton edit rather than just the first-only interval.

For s=3 let t count special groups HJJ. On a revisit at least 3−t groups disagree on a U interval and t on V. Absent the revisit at least t groups disagree on each. Since ceil(5h/3)≥5h/3 this gives at least 5[(1−t/3)X+(t/3)Y]. For s≤2, if a≥c, staying at the first event wins by the same argument with cost 2h on up to two required groups. Assume a<c below.

* For s=1, beyond the pure choices, the remaining profile exceeds 2Y by 2V+2W+c/3≥q since ℓ+c>1/2.
* For s=2 the mixed profile 2X+2Y+q cannot win. A profile 4Y+2X could beat 4X only if pc>2(a+(1−p)c), or 3pc>2(a+c). This gives 2X>4(a+c)ℓ/3≥q, so it loses to 4Y+q.
* The remaining two-file candidates are 4V+2U+2W+c/3 and 5V+4(1−p)U+2W+c/3. The first can beat 4X only if (4p−2)U>4V, in which case it exceeds 4Y by at least 4V+2W+c/3. The second exceeds 4Y by V+2W+c/3. Both lower bounds cover q since ℓ+2c≥1.

## Which investigation is worth buying?

The placement changes at τ=(1+(V+q/g)/U)/2. For a calibrated finite signal with posterior P, E P=p, the gross saving in leading units is

    2gU [E (P−τ)₊ − (p−τ)₊].

It is positive exactly when posterior mass occurs strictly on both sides. A paid investigation is useful at leading order if this exceeds its cost in the same normalized units. This specializes the [decision comparison of experiments](https://www.econ2.jhu.edu/people/karni/blackwell%27stheorem3_20.pdf) to a derived software architecture threshold. The formula needs calibrated probabilities; it does not infer them from the current trace.

Sol forecast481 gave two forecasts at p=1/2. Set s=2, a=13/96, ℓ=1/2, c=35/96 so τ=4/5. An equally weighted posterior of 1/4 or 3/4 yields about 0.189 bits of mutual information and no improvement. Posterior 0.45 with weight 8/9 and 0.9 with weight 1/9 yields about 0.065 bits yet saves 7/432 in normalized reads. This establishes a strict reversal under identical acquisition cost.

Python3.13.12 -B offline.py reproduces first.txt. Exact nondominated enumeration and positive denominator-32 grid at prior endpoints and the action intersection when in range. 61204 units including replay. Inference unknown. Next optimize sets of independent forecasts and test whether individually worthless questions can jointly pay.
