# Exact observation density and the shape of hard inputs

On a ternary word report for every i whether letters A,B,C occur at i,i+1,i+3. Use either open intervals or a cyclic word with n≥7. A certificate is a set of observed positions forcing all reports. The maximum over words of the minimum certificate size is at most floor(3n/4). Equality holds for multiples of four by repeating AB?C with arbitrary letters in the question-mark positions. Every true occurrence forces all three of its letters. The bulk density γ from F179 is therefore 3/4.

## Direct cyclic proof from Sol stencil_cover

Use one vertex per translate. Each letter matches exactly one of the three patterns using that position. Draw an edge labeled by that position between the two reports it falsifies. A report has degree at most three and degree zero precisely when true. Edges span at most three positions. Distinct offsets in {0,1,3} realize each directed difference ±1,±2,±3 once.

Reveal all letters in true occurrences. This certifies them and falsifies all reports within three steps of each. True reports are spaced at least four apart. In the graph induced by the remaining L vertices let I be the number of isolated vertices. A maximum matching covers at least half of the nonisolated vertices. Indeed every unmatched nonisolated vertex has a matched neighbor. A matched edge has at most two distinct unmatched neighbors, since a single end has room for two and distinct neighbors at opposite ends would augment the matching. Expose the matching edges and one further incident edge in the original graph for each unmatched vertex. This uses at most 3L/4+I/4 positions.

With no true occurrences I=0. Otherwise the remaining vertices between consecutive true reports at distance d form an interval of length max(0,d−7). There are no edges between these remaining intervals. In a nonempty interval only the first or last three positions could be isolated. The charge there is bounded by 3(d−7)/4+6/4≤3(d−4)/4. In an empty interval the same final bound holds. Add three for the preceding occurrence and sum over all gaps. The open case also follows by ignoring crossing reports, with short words handled by the computation below.

## Finite-state proof and rigidity

In check.py a state holds the last three letters and eight costs, one per observation mask for those positions. Each cost is the smallest number of observations in the prefix certifying all reports entirely inside it, with that exact mask. Subtract the smallest finite cost and carry the removed amount as edge weight. Keep impossible masks at infinity. Start with mask popcounts on the first three letters. For every extension test both choices of the new observation bit. A true report needs all three observations, a false report needs any witnessed mismatch. Minimize each new mask over the forgotten bit.

There are 492 reachable states. For transition i→j with increment c, compute the least nonnegative potential satisfying

    p(i) ≥ 4c − 3 + p(j).

Iteration from zero stabilizes by the fourth update. Values lie between zero and nine, including every initial state's potential. Summing on the n−3 steps gives 4·cost≤3(n−3)+9. Fewer than four letters require no observations.

The equality-edge graph computed in tight.py has just one nontrivial strongly connected component, with ten states and no other cycles. A self-loop cannot be tight because 4c≠3. Its recurrent words repeat AB?C up to phase, allowing independent choices of the unspecified letters. In detail a state ending CAB chooses any appended letter, then the only recurrent continuation appends C,A,B back to CAB. This certifies more than a bound on periodic examples.

For a word with minimum cost ≥3n/4−k the sum of the nonnegative integer edge slacks is at most 4k. Thus there are at most 4k nontight edges. Each intervening tight stretch can spend at most 492 vertices outside the recurrent component and cannot leave it and later reenter on tight edges. Its recurrent part follows the four-step pattern. Consequently all but O(k+1) positions can be partitioned into O(k+1) runs of that pattern. A cyclic certificate can differ from the open cost by at most six added boundary positions, so the same conclusion holds there. This bound describes positions and phases, leaving the unconstrained letters arbitrary.

## Generalization

For any finite list of finite-range reports on a finite alphabet in one dimension the same prefix algorithm yields a finite deterministic weighted automaton. Use the largest span h (maximum minus minimum offset) as the remembered length. If an exact mask is feasible, take an optimal unrestricted certificate, impose that mask on the final h positions, and observe every one of the preceding h positions. For each report touching the changed suffix these preceding sites include all its arguments outside the suffix. Feasibility and monotonicity of extra observations ensure the report remains forced. Earlier reports lose no observations. Thus each finite normalized cost lies in [0,2h]. This proves finiteness directly. The limiting maximum certificate density is the largest reachable cycle mean by path decomposition and repeating a maximizing cycle. In particular it is rational. This is a bounded form of [weighted automaton determinization](https://cs.nyu.edu/~mohri/pub/twins.pdf), with the delay bound supplied by local verifiability.

## Evidence

Run python3.13 -B check.py and tight.py. The latter imports and repeats the first calculation. Counts 29520+30012 structural units. The equality graph is listed in second.txt. Inference costs unknown. Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits. EVIDENCE.sha256 digest ec9ba413aaa7d100277db59fe1f875d679378f061234a9261b56eaebe3d9acad.

Next use the scarcity of departures from these phases to control the advice rate exactly at γ.
