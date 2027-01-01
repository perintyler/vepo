# Exact parallel work with one local transfer per region

Use TIERS.md with deadline D≥7 and at least two strict input and two strict output leaves per guarded root. Every unknown leaf is preserved bijectively. Let L = min(r,1+floor((D−4)/3)), where r is the root count. C minimizes the sum of

    2 − [source level > target level] + [first level to last level]

over assignments to L ordered levels using both extremes. A local transfer stays within its region, possibly changing path. Let z count regions without one.

**Theorem.** The minimum work by deadline D is in **[C,C+2z]**. In particular for z=0 the exact optimum is C. On this class deadlines seven through nine admit polynomial exact synthesis, while every fixed deadline of ten or more gives an NP-complete budget problem. No bound on the number of helper addresses is required.

## Correction and strengthening of the lower bound

The timing argument in TWOPHASE.md and TIERS.md needs a qualification. A transfer using two moves may first enter its own root at the selected activation, or leave its target root in the selected release. The strict-before and strict-after times there apply when the move does not itself perform that boundary event. Such ties are already among the exceptional tokens in the earlier bounds. Here we account for them explicitly and eliminate the additive loss.

Select one uninterrupted occupation per root. Let a_i and b_i be its arrival and release rounds. Each region starts and ends with at least two strict descendants, so 2≤a_i<b_i≤D−1. No helper outside these regions is allowed by exact domain equality. Use fresh values absent from the competitor's constants to track survivors through moves.

Let A and B be the earliest and latest a_i. Bin each root by floor((a_i−A)/3) as in TIERS.md. If there is only one bin, no transfer is direct, and an assignment costing at most two per token exists by the imbalance rule. Otherwise retain the order and send the extreme bins to the extreme levels. First-level arrivals are at most A+2, last-level arrivals are at least A+3 and at least B−2.

A direct transfer requires a strict level descent. Thus only a first-to-last token using two moves can cost less than its charge. It saves exactly one. Its intermediate location must be a selected occupancy at some first-level root k, with b_k≥B. To see this, consider its two movement rounds.

* Unless the first move is its own source's selected activation, it enters parking by A+1. In the exceptional equality case it already occupies a first-level root.
* A move leaving parking cannot itself be the last-level destination's selected release. That would require entering that selected occupation at or after A+3. So the final arrival is strictly after the destination release and at least B.
* A different selected occupation of the parking region would have to finish strictly before parking starts or start strictly after it ends. Neither is possible since every release is at least A+1 and every activation at most B. These comparisons are strict because moves require vacancy and distinct simultaneous primitives cannot address comparable paths.

Now follow a token destined for k, different from the selected occupant. It reaches its final strict position strictly after b_k and hence after B. No direct move from any region is possible that late. If the source has a higher level, its charge is one and the excess pays the saved unit. If the source has first level, its charge is two. Three or more moves also pay. With exactly two moves, the same parking argument applies. This token occupies a selected first-level root with a strictly later release. Continue from that root.

Increasing release times force termination. These chains cannot merge. Each selected occupation belongs to one token and that token's destination identifies the preceding root. Initial deficit tokens end at the last level and continuations end at the first. Distinct terminal payments also have distinct destination roots. Thus every deficit is paid for separately, proving the aggregate bound C.

## Exact witnesses and complexity

TIERS.md routes each local token through a private child in two moves. Choose one such token wherever possible. Remove its two moves and replace the corresponding two constant root probes by moving that token from its source to the root and from the root to its target. Other endpoint positions in that region are incomparable within each phase. The token can remain at its initial leaf until the probe and at its final leaf thereafter. This saves two operations per covered region. The implementation independently checks all layers and recompiles the result.

With two levels the optimal division follows immediately from the difference of incoming and outgoing counts. With L≥3 a pair of opposite edges costs four within a level or across the two extremes, three otherwise. Identify the two extremes as one color. For r≥L this makes minimizing C equivalent to maximum (L−1)-cut on symmetric transfers. Any coloring has two vertices in some color by pigeonhole, so that color can be split across the extremes.

For any fixed deadline D≥10 pad with isolated vertices so r≥1+floor((D−4)/3). For two colors use [unweighted Max-Cut](https://doi.org/10.1016/0304-3975(76)90059-1). For more colors add a clique of K−2 new vertices for K colors and join each to all original vertices. Give each added edge weight greater than the total original weight. An optimum cuts all added edges since that is feasible, leaving exactly two available colors on the original graph. Encode weights by parallel opposite transfers. Add two local tokens per vertex to enforce the strict endpoint counts. Each contributes two fixed units. This proves hardness with exact attainment. Membership follows by the polynomial witness cap and address compression in TIERS.md. These are fixed-deadline claims and exclude the smaller feasibility thresholds below seven.

## Checks

Run python3.13 -B -m unittest test_locality. A nine-round witness activated its source at A+2 by the parking move itself. Its work was 13 against the exact optimum 12. Checks covered 5,760 lifetime tuples, 1,392 initial and 1,764 continuing timing cases. All 1,096 simple graphs on three through five vertices had exact ten-round schedules agreeing with exhaustive cuts. A separate four-token round search matched all 35 cases with a local token everywhere and satisfied the stronger bounds in all 42 cases.

Using all 425 names and typed values of d6036f206787580a4b0f6d8548b43e1579589ecf we repeated the three synthetic six-region redistributions of TIERS.md, keeping the first value of each region local. Recompilation and reversed-layer replay agreed. All numbers below are now exact logical optima.

| deadline | rotation | rank redistribution | paired regions |
| ---: | ---: | ---: | ---: |
| 7 | 849 | 850 | 849 |
| 10 | 640 | 743 | 640 |
| 13 | 570 | 708 | 640 |
| 16 | 570 | 697 | 640 |
| 19 | 569 | 686 | 640 |

Sat Dec 19 21:21:42 UTC 2026 parent 2aad76c8999c4d6aa8ad217179b2df00a9edba97ad1bc0b69a1ba7422c6f6d5e new 2d971d123d4e8495de230d9528315139404d73419ef394dc0ddf1d2afdb4fed8 op 3389. Clean CLI MCP 2bb27f6. Verified 421 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 439 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol locality_review caught timing tie, corrected here for 164 and 165. Next characterize additive contextual prices.

Evidence manifest SHA-256 3949b006b7c381dc0bf4621b36dcfad9a28059a5f36c24b17af467139f96fff9.
