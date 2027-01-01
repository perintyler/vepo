# One budget decision can improve the failure exponent

Fix a menu of three forest actions plus idle. One tick of length costs one tick of work and survives independently with probability 2/3. A check costs one tick. Thus the hazard unit per tick is ln(3/2). A wave starts at the deepest verified state, advancing by the maximum successful depth, or zero on complete failure. The chosen actions may use feedback, and all histories must respect the same cost cap. In m waves allow 7m/2 ticks of work and require progress at least 31m/40 ticks. Write v=31/40.

| Action | Plan | Cost | Advance |
|---|---|---:|---|
| A | Two independently checked one-tick attempts | 4 | One with probability 8/9 |
| B | One checked one-tick attempt | 2 | One with probability 2/3 |
| C | One two-tick path checked only at its end | 3 | Two with probability 4/9 |
| Idle | No operation | 0 | Zero |

**Theorem.** Every fixed schedule has asymptotic failure exponent per wave below 0.01215. A causal schedule with just one decision based on previous progress has liminf failure exponent above 0.01240. This is a separation for the stated menu. Other possible forest actions, including checking a chain at both depths, are not available in this example. There is no conclusion about strict separation for an unrestricted continuous menu.

## Fixed schedules

For x∈(0,1] the moments M(x)=E x^D for A,B,C respectively are

    (1+8x)/9,    (1+2x)/3,    (5+4x²)/9.

Write h_i(x)=−ln M_i(x). For a fixed limiting frequency vector w, the failure exponent is

    sup_x [v ln x + Σ w_i h_i(x)].

The exponential Markov bound gives one direction. For the other, tilt each independent wave by x^D to a mean slightly below v and apply concentration and change of measure as in F118, now for a lower tail. All nonidle actions have an atom at zero and v>0. Mean below target gives zero rate directly, and equality follows by vanishing tilts. This applies along any convergent subsequence of feasible frequencies, covering schedules without a limiting allocation. Randomizing a schedule in advance cannot improve the best deterministic failure probability.

At each x the maximizing w can be a vertex of the simplex cut by the cost cap. A dominates B and C in h since M_A≤M_B,M_C. Thus it suffices to try the three full-cost vertices, in A,B,C order with unused mass idle,

    (3/4,1/4,0),   (1/2,0,1/2),   (7/8,0,0).

Their individual optima are bounded above by 0.01214259, 0.01212810 and 0.00004431, respectively.

## One adaptive choice

For m divisible by four start with m/2 waves of A. If their progress is j, the two alternatives for the second half are

* m/4 each of A and B, with failure bounded by x^(j−mv) [M_A(x) M_B(x)]^(m/4),
* m/2 waves of C, with failure bounded by y^(j−mv) M_C(y)^(m/2).

Both satisfy the cap. Take x=(818/1000)² and y=(898/1000)². Choose the smaller bound. The conditional failure is at most the geometric mean of the two. Integrating this mean over j gives an unconditional exponent at least

    v ln r + h_A(r)/2 + [h_A(x)+h_B(x)]/8 + h_C(y)/4,      r=√(xy).

The certified value exceeds 0.01240584. For arbitrary m use the largest multiple of four below or equal to m with idle padding and the original target in the bound. Only a bounded term in log probability changes.

The common first half matters. The bound exceeds the average of the two fixed-schedule bounds at x,y by the strict concavity gap of h_A in ln x, scaled by the prefix fraction. At this target the schedules are nearly tied but their least favorable prefix outcomes differ. A decision after observing progress exploits that difference. Sol feedback_gap independently found the same mechanism for a different menu with a free nontrivial prefix action.

## Evidence

Python 3.13.12, python3.13 -B verify.py searched for a crossing before selecting rationals. Then python3.13 -B exact.py enclosed both sides. Tilted means are increasing in x. The script uses 24 bisections from [1/2,1], then the odd series for log with 12 terms and a geometric remainder, all rational. It also computes exact finite failure probabilities by convolution for multiples of 40. At 40 waves the adaptive probability was 0.098048 versus 0.109550 and 0.139902 for the two complete fixed schedules. At 160 it was 0.013374 versus 0.018160 and 0.021780. These finite comparisons do not evaluate every fixed schedule. The exponent bound covers them all. Charged 4224+11684 under 180000. Inference costs unknown. Manifest 8925f26584dea96c330477051a9996ed742a8c2bb6f8f0f73954f80964268900. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Nitinawarat, Atia and Veeravalli](https://arxiv.org/abs/1205.0858) show a causal advantage for a three-hypothesis controlled sensing example. Here the objective is a one-sided cumulative progress event under a hard cost and wave limit. The F118 success-exponent equivalence and F119 abundant-feedback reduction both survive this example, which concerns a different tail with scarce waves. Can recursive use of geometric averaging recover the exact adaptive failure exponent?
