# The exact failure exponent as a deterministic game

A wave action a costs C_a≥0 and yields nonnegative progress D drawn fresh from a finite distribution P_a containing zero. Include idle, a zero-cost action with zero progress. Choose actions causally using all past results. The budget is mc on every history across m waves. Failure means total progress strictly below mv, with c,v>0. Write f_m for the least attainable failure probability (infimum allowed).

Two menus are treated. The first is any finite set as above. The second allows **all** finite preplanned forests with independent arc survival exp(−length), total work equal to length plus τ>0 per check, and progress the deepest successful check or zero. Only verified progress carries forward. Tree outcomes beyond their scalar progress can be observed, but future laws depend on the chosen new action alone.

## The game

For each finite menu define

    L₀(b,t)=0 for t≥0 and +∞ for t<0,
    L_n(b,t)=max_{C_a≤b} min_Q [KL(Q||P_a)+L_(n−1)(b−C_a,t−E_Q D)].

Q ranges over distributions on the action's possible progress values. The maximizing player chooses the action. An opponent purchases a smaller mean using relative entropy in nats. It must keep the **sum of the means** at most t. There is no random sampling in this game.

**Theorem.** For a finite menu,

    lim_{m→∞} −ln f_m / m = A(c,v) = sup_{k≥1} L_k(kc,kv)/k.

For the full forest menu use the supremum of these rates over finite submenus containing idle. Both limits admit finite approximations with error tending effectively to zero at positive c,v (for explicit numerical input, as specified below). Every finite game supplies an implementable feedback bound at all integer multiples of its horizon. This is the exponent of failure, distinct from the exponent of success in F118. In F120 every static allocation falls short.

## Computing the game by mixing slopes

For fixed budget, L_n is a nonincreasing closed convex function of t, finite on [0,∞), infinite on negative targets. Indeed minimization over Q preserves joint convexity in (t,Q) after projection, with closedness by compactness. A finite maximum preserves convexity. The zero outcome makes nonnegative targets feasible. Zero loss suffices at targets above n times the largest progress. Define

    G_n(b,s)=inf_{t≥0} [L_n(b,t)+s t],    h_a(s)=−ln E exp(−sD),   s≥0.

Then G₀=0, and

    L_n(b,t)=max_a sup_{s≥0} [h_a(s)+G_(n−1)(b−C_a,s)−s t].

For a fixed affordable a take the infimum of the action's game value plus s t. Write t=t′+E_Q D with t′≥0. The result separates into G_(n−1) and the minimum of KL+s E_Q D, equal to h_a(s) by normalizing the exponentially weighted probabilities. Convex biconjugation for the fixed action proves the formula, including at t=0 by right continuity. Only then take the maximum. G_n is the least closed concave nondecreasing majorant of the pointwise maximum over actions of h_a+G_(n−1). Thus replacing a curve by a chord between two supporting actions can improve the next wave's bound because the actual action can be chosen after progress is seen.

For an operational guarantee choose the current action and a supporting slope giving the supremum to desired accuracy. After observing D choose the continuation for t−D. Since L_(n−1)(b−C_a,t−D)≥G_(n−1)(b−C_a,s)−s(t−D), the inductive conditional failure bound exponentiates and averages to give f≤exp(−L_n), in the infimum sense. The bound is trivial at t≤0. The same argument works with a grid of slopes and chords lying below the true concave majorant. Each chord represents geometric interpolation of exponential bounds holding for every continuation target, as in F120.

With finite rational menus one can also approximate the full game uniformly. Restrict to slopes up to S and a grid of mesh h. Beyond S the omitted change of any h_a is bounded by ln(1+(1−p₀)exp(−S d₀)/p₀), where p₀ is the smallest zero mass and d₀ the least positive progress. The all-zero menu is trivial. Use a continuous piecewise linear interpolation with constant continuation beyond S. The per-action uniform error is at most the larger of that bound and h times maximal progress, by Lipschitz continuity. Max and concave majorant are nonexpansive in uniform norm. Iteration accumulates at most n times this error, and piecewise linear curves use the ordinary upper hull at grid points. Interval errors in the sampled h_a values can be bounded the same way.

## The lower guarantee at arbitrary horizons

For integers r,k≥1,

    L_(rk)(rb,rt) ≥ r L_k(b,t).

Repeat each chosen action for r consecutive steps. Average the opponent's r distributions as the corresponding response to the k-step game. Mean consumption scales exactly and convexity of entropy gives the bound. For arbitrary m use r=floor(m/k), reserve idle for the rest, and pass the target mv/r to the k-step game with budget kc. As m increases this tends to kv. Continuity at positive targets proves liminf of the exponent ≥A.

## A change of measure and a finite upper bound

Fix k. Let J be the number of menu actions, H=Σ C_a, q=ceil(m/k). Against any actual controller use the minimizing strategy of a game with k+J steps, budget kc+H and target kw for 0<w<v. The opponent groups occurrences of each action separately, even if their occurrence times interleave.

When an action has no open group, present that action once to the game, obtain the response Q, and use Q as the conditional law for its next q uses including this one. Close the group after q uses. At most k completed groups and one incomplete group per action are needed. At every prefix the completed groups have cost at most mc/q≤kc, and incomplete groups cost at most H. Thus every move is affordable. Pad the game with idle. Because mean progress and entropy are nonnegative, on every history the changed actual law has

    sum of conditional means ≤ qkw,
    sum of conditional relative entropies ≤ q L_(k+J)(kc+H,kw).

This applies to randomized policies by leaving the action-selection mechanism unchanged and to extra observations by preserving their conditional laws given progress. Under the changed law the deviation from conditional means is a martingale with variance O(m), uniformly over policies. Since qkw≤mw+O_k(1), failure occurs with probability tending to one. Binary relative entropy and the chain rule then give

    limsup −ln f_m /m ≤ L_(k+J)(kc+H,kw)/k.

Let w increase to v. Sol game_audit checked the budget at every prefix and the strict target slack needed before this limit.

Set d=max(J,ceil(H/c)). Additional budget and steps cannot reduce L. Thus the upper bound at v is at most

    L_(k+d)((k+d)c,kv)/k ≤ (1+d/k) A(c,kv/(k+d)).

A is convex and nonincreasing in v, bounded by the largest negative log of a zero mass. Hence continuous on v>0. Sending k to infinity proves equality. For an explicit bracket compare the last finite game with the same horizon k+d at target (k+d)v, divided by k+d. For k≥2d, convexity and the bound M on normalized game value at v/2 give a gap at most 8Md/k, by the secant bound on [2v/3,v]. This also allows a slight budget inflation with proportionally many idle steps if costs have to be rounded.

## No finite action restriction for paid verification

Let A_* be the supremum over finite forest menus. This is again convex and nonincreasing in v. Uniformly over menus

    A_*(c,v) ≤ (c/τ) [−ln(1−exp(−v))].

The opponent conditions every forest on D≤v, a legal mean. Probability of this event is at least (1−exp(−v)) raised to the number of checks, since failure events are decreasing in independent arc survivals (Harris association). This bounds relative entropy by a constant per paid check. In particular A_* is continuous on v>0 with an explicit local secant bound.

Take 0<ε<v/4. For actions costing above N use their true laws in the change of measure. Their conditional means satisfy

    E D ≤ ln E exp D ≤ ln(1+C_a/τ)

by bounding the exponential of a maximum using the individual checks. Choose N so that c ln(1+N/τ)/N≤ε. Their total conditional means are at most εm, and they need no relative entropy. Feed idle to the grouped game on these occasions.

For all cheaper actions prune unused arcs and resolve into binary trees with at most 2 floor(N/τ) arcs, using zero arcs for internal named checks as needed (a root check can simply be discarded if it adds no progress). Round lengths down on a mesh small enough to lose at most ε in any depth. There is now a finite menu of rounded forests with no greater cost. Under common independent uniform draws on arcs, actual progress is at most rounded progress plus ε. Lift each changed law on the rounded progress by taking the original coupling conditional on that rounded progress. Its entropy on actual results is at most the entropy paid in the game by the log-sum inequality. Its conditional mean exceeds the chosen rounded mean by at most ε.

Run the finite upper argument for this menu at v−2ε, taking w strictly smaller until after the limit. The cheap outcomes have bounded second moments. The large actions have conditional second moments O(log²(2+m)) since P(D>x)≤min(1,(mc/τ)exp(−x)). Martingale concentration still applies. Taking k to infinity gives an upper bound by the rounded menu's A(c,v−2ε), and therefore by A_*(c,v−2ε). Conversely the true controller can run any finite submenu, including these rounded plans. Taking ε to zero proves the assertion. The gap is effective by applying the uniform convexity secant bound to the *same* rounded menu at v and v−2ε. This is a large enumeration, with no efficiency claim. Inputs with rational costs and lengths or ordinary computable probabilities and decidable cost comparisons suffice. For ambiguous numerical budget comparisons in a fixed finite horizon, a small extra budget in the upper game is absorbed by extra idle steps as above.

## Evidence

Python 3.13.12, python3.13 -B verify.py. The F120 menu at 31/40 progress per wave and 7/2 budget gave a numerical lower estimate 0.01250308 from four steps on the grid s=j/64, 0≤j≤64. Eight gave the same rounded value. Six gave 0.01219931. Convergence need not be monotone across unrelated horizon lengths. These are floating examples of the majorant recurrence, not interval certificates. F120 contains the separate rigorous gap above static schedules. Charged 88048 under 180000. Inference costs unknown. Manifest 4717cd81f4ce043587417fc27750018e5af0b68ab93b0f2b9e5bd9199b6a7c8a. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Sandholm and Staudigl](https://cris.maastrichtuniversity.nl/ws/files/53405163/Staudigl_2018_Sample_Path_Large_Deviations.pdf#page=16) describe an entropy-cost dynamic program for a Laplace principle. Here the deterministic game spends conditional means, groups occurrences independently of their order and yields two finite bounds for a strict failure probability under hard resources. It also explains the operational meaning of concavification in the tilt. Can a small rational witness for this feedback strategy drive actual saved-revision choices with an independently checked reliability bound?
