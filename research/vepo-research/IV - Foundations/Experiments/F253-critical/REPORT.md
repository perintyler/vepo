# Equal marginal exploration need not give equal verification power

As F251–252, m free actions, H=h+1 gaps, r independent positive histories. Let protocol δ=0 mean independent uniform gap assignment and uniform tie orders. Let δ=1 mean uniform permutations conditional on checkpoint order. Both give every action identical marginal distributions over gaps. Suppose

    H ∼ b sqrt(m) log m,   2r/H = log m + c + o(1)

with b>0 fixed. The probability of certifying connectivity tends to

    exp(−2 exp(−c) − (1+δ) exp(−3c/2)/b).

This separates the two protocols asymptotically. The individual coverage probabilities agree. Their pairwise obstruction intensities differ by a factor of two.

## What needs counting

Call an action a left zero if it never occurs in gaps 0,1. Count an ordered left pair (x,y) when x visits these gaps exactly once, y shares that gap and occurs after x in gap 0 or before x in gap 1, and y avoids gap 0 in all other histories. Define the two right events by reversal. A pair always gives a two-cycle in F251. A zero does so with probability tending to one conditional on its occurrence, since many other actions avoid gap 0, by the conditional spacing argument of F252.

As in F252, complements and interior duplicate columns can be ignored with probability tending to one except duplicates explained by zeros. Any remaining left obstruction requires an available right edge y→x in an equal-column class at the first checkpoint. The expected count with x making two or more visits is O(m² exp(−3r/H)(r/H²)²)=o(1). For a sole visit in gap 1 the required order agrees with the definition above. For a sole visit in gap 0 the entire column class occurred in that one gap-0 history, with a total order there. Its available left edges follow the order. A cycle needs a right edge going backwards, necessarily giving the required pair (choose the backward edge itself). This proves the reduction, also covering several right edges. The last checkpoint is symmetric.

## Means and joint limit

A single left zero has probability (1−2/H)^r. A single ordered left pair has probability

    r (1+δ)/(H(H+δ)) [1−3/H+(2+δ)/(H(H+δ))]^(r−1).

For the marked visit either of two gaps works but only one relative order per gap does. The squared length of one gap has expectation (1+δ)/(H(H+δ)) by fixed equal spacing or uniform random spacings. In every other row x avoids two gaps and y avoids one, with both hitting their excluded regions with probability (2+δ)/(H(H+δ)). The one-side means therefore tend to exp(−c) and (1+δ) exp(−3c/2)/(2b).

Here is the mixed factorial moment argument contributed by Sol poisson253, extended to both protocols. It handles correlation between the histories of distinct actions under shared spacings. Compare standard [Poisson approximation for rare dependent events](https://dornsife.usc.edu/larry-goldstein/wp-content/uploads/sites/221/2023/06/AGG-1.pdf). Directly classifying overlap patterns here avoids assuming independence between disjoint pairs.

For fixed moment orders identify the action labels among the chosen events in all possible ways. Group the marked visits required by pairs according to history and gap. Write R for the number of marked histories, B the number of occupied history-gap groups, K the sum of their distinct label counts and V the number of distinct labels overall. S counts distinct label-and-side requirements to be a zero or a pair's first member. T counts distinct label-and-side requirements to be a pair's second member, ignoring those already included in S. Discard inconsistent diagrams. Each pattern contributes at most

    O(m^(V−S−T/2) r^R H^(−K)).

Indeed unmarked rows have avoidance probability 1−(2S+T)/H+O(1/H²), with r/H²=o(1). For marked rows fixed-order joint spacing moments cost O(H^(−K)). Choosing actual labels and marked histories gives the other factors. All constants are for fixed moment orders.

If U labels have no strong (S) requirement, 2V−2S−T≤U. Also K−B≥U since each group has a strong member and every weak label appears somewhere. Since R≤B, the exponent V−S−T/2+(R−K)/2 of m is nonpositive. At equality the remaining log factor is (log m)^(2R−K). Every group has at least two labels. Thus only patterns with distinct marked rows per group and two labels per group survive. Equality also requires one strong requirement per strong label, one weak label per group used once overall, and one weak requirement per weak label. The source of a pair has only one marked visit on its side. It cannot also be a zero there. The factorial moments preclude selecting a given event twice. Consequently the survivors use disjoint labels throughout.

For these patterns the marked row probabilities factor to leading order. Conditional on a specified joint hit, other fixed labels hit their own excluded regions with probability O(1/H) by the next spacing moment. The disjoint unmarked probabilities factor up to relative 1+o(1) after r rows. The number of choices of distinct labels and marked histories is asymptotic to the unrestricted count. The mixed factorial moments therefore converge to products of powers of the displayed means, giving four independent Poisson limits. Excluding all four counts gives the stated probability.

## Evidence

Python 3.13.12 -B corrected.py, seed 253. The initial events.py failed after the independent-gap group because the gamma sampler needed its explicit scale. Both logs and scripts retained. Corrected run uses 1800 panels and about 7.47 million expected extreme placements. Including the failed run 2701 starts. For b=c=1 it samples just the four boundary gaps. At δ=1 sample four independent exponentials and the sum of the remaining H−4 as a unit-scale gamma, then normalize. Sequential binomial counts and uniform sampling without replacement give ordered occupants of these gaps. Right gap positions are interpreted in reverse order. The output lists protocol, m,H,r, panel count, predicted zero and ordered-pair means across both sides, sampled means, and the number of panels with neither event.

At m=1024 the exact means for pairs are 0.2482 and 0.5031, sampled 0.1867 and 0.5067 over 150 panels per protocol. No counted event occurred in 59 and 44 panels respectively. These are boundary statistics. They do not measure exact finite connectivity or prove limiting independence. Saved 4504f4f78106c2d1a4d98053e04aa7df3c3ca12eabd6b8de003028637c97d77c, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 591b3a5a0afe4251c9195b4cf0a5970250f5bd4983dcfa5e9f09bc49e5323861. Inference unknown.

Next design nonuniform independent investigation laws with a better threshold. Ask how much shared structure or inter-agent communication is necessary to obtain designed panel efficiency.

