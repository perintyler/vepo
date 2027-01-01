# A universal bound for adaptive speculation on trees

Use F163's rooted tree of independent arbitrary unknown transition tables. Every output width is m≥2, root input is known, per-node query prices are positive and every realized output is required. A deterministic protocol can use R adaptive batches. Let D be the minimum worst-case cost and S the least fixed assignment price, one query at strict wave records and m elsewhere.

    S ≤ C_m D ≤ e D.

Here C₂=1.5, C₃=1.75 and C_m tends to e. These are sharp factors for the charge calculation below. They need not be sharp for real protocols. F163 gives examples with S/D approaching at least 4/3 as m grows, and at least 6/5 for m=2. Whether 4/3 suffices remains open.

## From adaptive histories to static schedules

Remove duplicate requests and run a correct protocol on independent uniform permutation tables, with a uniform root output. The protocol is required to work on arbitrary functions. Hence on every realization it queries every actual entry, since changing just one missed actual entry would change a required output. Denote node i's first actual query wave by w_i and its total count by q_i.

Fix a common threshold T∈[1,m]. Call a node cheap if q_i≤T. Keep the cheap nodes whose w_i strictly exceeds all cheap ancestral w's. Assign their w_i as static labels and put the rest in wave one. The root is kept. Every other kept node exceeds the root and all its kept ancestors, so this labeling pays one at kept nodes, at most m elsewhere.

A cheap non-kept node i had, at the start of the wave when its true entry was queried, some strict ancestor with an unqueried actual entry and fewer than T previous queries. Indeed an eventual cheap ancestor of equal or later w has at most floor(T)−1 previous queries. In a wave with that property, the probability of hitting the true entry at i is bounded as follows.

Fix the transcript just before that wave. Pending requests are now fixed. All unseen portions of the permutations are conditionally independent and uniform on their available labels, since any consistent completion produces the same transcript. Reveal the actual path of inputs down to the first qualifying ancestor, testing whether the input was previously queried before revealing its output. If it exists, this ancestor has at most floor(T)−1 exposed entries (use this integer criterion in the search). Its output is uniform over at least m−floor(T)+1 choices. Even after exposing all subsequent maps up to the input of i, this remains a uniform distribution on a set of the same size by bijectivity. If the qualifying ancestor is the root its unqueried output is uniform on all m labels, also sufficient. Crucially we search using prior counts and actual inputs alone. We do not condition on eventual cheapness.

In the wave count only requests within the first floor(T) at i, ordering each batch in a fixed manner. Each such request hits under the qualifying event with probability at most 1/(m−T+1). A union bound and summation give an expected static charge bounded by the expectation of

    B(q,T) = 1 + (m−1) [ 1{q>T} + min(q,T)/(m−T+1) ].

This bound can exceed m on an individual history. It is an expectation bound and clipping the expression before averaging is unjustified.

## A single distribution works for every tree

Draw t with density 1/(1−t) on [0,1−1/e], set T=1+(m−1)t and put x=(q−1)/(m−1). The expected charge is at most

    1 + E[1/(1−t)] + (m−1) E[1{x>t} + min(x,t)/(1−t)].

The first expectation is e−1. The second vanishes at x=0 and has derivative 1/(1−x) + ∫_x^{1−1/e} (1−t)⁻² dt = e until it becomes constant. This gives e q. All sampled static labelings cost at least S. Sum with node prices and bound expected protocol cost by worst cost.

## Exact finite minimax of this bill

Consider integer T, including the trivial T=0 bill m. The best factor max_q E_T B(q,T)/q is achieved by placing mass m/[(m−1)(m−t)] at t=1,2,… until the total would reach one, then filling only the remaining mass at that last t=K. Write p_t for these masses, g(q)=E B(q,T), and C_m=g(1).

For 1≤q<m, the forward difference divided by m−1 is p_q+Σ_{t>q} p_t/(m−t+1). It equals C_m/(m−1) up to q=K−1 by substitution and telescoping, then weakly decreases. Thus g(q)≤q C_m with equality through K. Also K/m→1−1/e by the harmonic sum, so C_m→e by the corresponding integral.

For the matching certificate let h=Σ_{j=2}^K 1/(m+1−j), u=h/[m(1−h)]. Since h<(m−1)/m, place probability 1−u on q=1 and (1/m+u)/(m+1−q) on q=2,…,K. They sum to one. For t=1,…,K, E_q B(q,t) is constant. Indeed writing N_t=(m+1−t)Pr(q>t)+E min(q,t), one has N₁=1+mu and N_{t+1}=N_t−(m+1−t)Pr(q=t+1). The chosen probability is N_t/[(m−t)(m+1−t)] for t<K, making successive bills equal. Larger t only increase the second term after the indicator vanishes. Threshold zero costs m, at least the common expectation since at t=1 the indicator probability is u≤1−1/m (from h≤1−1/m). Hence every threshold mixture has factor at least E_q B(q,1)/E q = C_m, by equality on both supports. This proves sharpness only for the bill. The limit already follows from the primal formulas. Noninteger thresholds cannot improve this bill since rounding down preserves the indicator and reduces its other term.

## Checks and relation to prior work

Run python3.13 -B saddle.py. Exact rational evaluation compared every pure response to both mixtures for 2≤m≤80 in 220589 payoff units. Sol hedge_bound independently checked the two-wave permutation approach, without a general bound. Inference costs unknown. The proof shares the distributional threshold idea of [randomized competitive algorithms](https://www.researchgate.net/publication/220780194_Competitive_Randomized_Algorithms_for_Non-Uniform_Problems) and [ski rental equalization](https://disco.ethz.ch/courses/hs19/des/lectures/des_chapter9-4on1.pdf). Here it converts partially exposed table histories into global wave assignments. The threshold is for analysis only.

Saved dc4d02d1284153268c2f5768305572ce478435e0832491535195fcb295d67627, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edit. EVIDENCE.sha256 digest a616e3ae244f923470801e2799833b43a3b4cd91dfc2952a7f5824cf9c14cd4e.

Next test whether the cost of speculative queries is better characterized by the value of learning a single input early. Implement a replayable scheduler for arbitrary widths.
