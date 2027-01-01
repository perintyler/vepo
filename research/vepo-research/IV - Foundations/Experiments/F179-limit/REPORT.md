# A bulk law for verification despite shared reads

Each site of a d-dimensional lattice holds one of q letters. All configurations are legal. For a fixed finite list of finite-range functions require the value of every translate. In boxes take only functions whose support is entirely present, or wrap periodically. A read of one letter costs one, with all reuse free. A deterministic verifier may use R≥1 simultaneous batches and an informed worker's message. It must reject or return the exact results, and some message must succeed on every configuration. The question is the number of advice bits per site.

On an open L-box with L^d sites put

* γ_L equal to the maximum over inputs of the least number of revealed letters that force all reports, divided by L^d.
* p_L(λ)=−log₂ v_L(λ)/L^d, for λ≥0. Here v is the F176 one-task game, maximizing minimum expected conclusive score over mixtures of message-free strategies, discounting k reads by 2^{−λ k}.

Then γ_L and p_L(λ) have limits γ and p(λ) shared by periodic boxes. For every fixed density b>γ and a hard budget floor(b n^d) on an n-box, the exact limiting advice rate is

    ρ(b) = sup_{λ≥0} [p(λ)−λ b].

At b<γ even unlimited advice is insufficient for all large n. The equality case requires separate treatment because a sublinear boundary discrepancy may prevent feasibility. The construction requires no probabilistic model of the actual instance. It is a limiting reduction to finite games, which can themselves be expensive.

## Surface control

Partition a large box into disjoint complete L-boxes, leaving strips of width below L. Ignore reports crossing boxes for a lower bound. For an upper bound read all sites in the leftover strips and every atom in a crossing support. If the maximum coordinate diameter of a support is h, the latter sites of complete boxes lie in boundary bands of thickness h. The fraction of extra reads is at most 2dh/L+O_d(L/n), including periodic cuts.

The hardest certificate size adds across disjoint boxes by the product domain. For discounted success the game value multiplies. The upper on value uses independent minimizing priors and the backward transcript induction in F176, allowing globally adaptive choices. Independent optimal mixtures give the other direction for every input. Outside probes cannot help a verifier on just the retained boxes in the worst case since those sites can be fixed constants. Conversely extra reads can all be made in the first wave and cached. This lowers the score by at most the discount for that many reads.

Consequently the lower limit of each normalized quantity is at least each open block value. The upper limit is at most that value plus 2dh/L for γ, or 2dhλ/L for p. Sending L to infinity proves existence, equality with the supremum of open block values and the explicit finite-block errors.

## From discounted success to a cover

Directly by the definition of the game a uniform random choice among M valid message policies gives v_n(λ)≥2^{−λ floor(b n^d)}/M. This proves the lower rate. For the upper rate choose L large and reserve η>2dh/L of the budget for boundary sites with b−η>γ. On all complete boxes use F176 with budget (b−η)L^d per copy on average. As n grows there are arbitrarily many independent complete boxes. Holding L fixed, type-cover overhead is sublinear in their number, and the reserved slack accommodates leftover strips and rounding. Hence the upper limit of the rate is at most

    sup_{λ≥0} [ p_L(λ) − λ(b−η) ] ≤ ρ(b−η).

Guessing a uniform input and reading its minimum certificate gives p_L(λ)≤log₂ q + λγ_L. So at b>γ only λ≤log₂ q/(b−γ) need be considered. The rate is continuous there. Let L grow and η vanish. In particular the difference between the limiting rate and the open-block transform at the same b is at most 2dh log₂ q / [L(b−γ)]. These are direct tiling arguments related to [entropy limits and subadditivity](https://arxiv.org/abs/1502.07459), specialized to discounted adaptive inspection and sound worst-case advice.

## A one-dimensional example with linear communication

Sol lattice_rate and the lead independently obtained the same ternary observable. Site i reports whether the letters at i,i+1,i+3 are respectively A,B,C. Consider cyclic n≥8. A site is pivotal if changing just that letter can change a report. Each letter matches the requested symbol of exactly one translate. Occurrences are spaced at least four apart because closer ones require conflicting letters. If there are H occurrences, 3H sites match them and the remaining letters support at most (n−3H)/2 translates with exactly two matches. Every pivotal position belongs to a true occurrence or is the missing match in one of these latter translates. The pivotal count is at most 3H+(n−3H)/2≤7n/8.

Remove three positions near a cut from consideration. One residue class modulo four then supplies at least n/32−1 nonpivotal positions that can be omitted jointly, since no report contains two of them. Thus γ≤31/32. Repeating occurrences with period four gives γ≥3/4. A message naming which letters to skip suffices in one batch.

Yet in one batch at density b<1 a fixed message omits at least (1−b)n sites. For a skipped site i the event x_{i+1}=B and x_{i+3}=C prevents certification. Under uniform independent letters its probability is 1/9. Among omitted sites a third can be selected with disjoint event supports by greedy selection since the conflict graph has degree at most two. One message therefore succeeds on at most (8/9)^{(1−b)n/3} of inputs. Where feasible the advice rate is at least (1−b)log₂(9/8)/3. This is a local rule with overlapping reads, strict savings in required observations, and extensive communication at any strictly sub-full feasible density.

## Evidence and scope

Run python3.13 -B check.py. Enumerated cyclic configurations through nine sites, checking occurrence and pivotal counts using 249318 translate evaluations. Model costs unknown. Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot changes. EVIDENCE.sha256 digest ff69f98077aacd36eb882cb544dd8de8589dee55c7f3414a8bba3f1ed7c09ccf.

Next determine the actual critical certificate density of the ternary rule. It may differ from the maximum density of pivotal sites since simultaneous omissions can interact.
