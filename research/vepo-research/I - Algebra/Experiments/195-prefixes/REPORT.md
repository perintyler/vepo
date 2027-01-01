# Counting-optimal local union with a public prefix

The Git history in BROADCAST admits 20-bit reports with two independently mergeable private fields of at most eight bits, given a shared variable-length prefix. A 19-bit report of any kind cannot distinguish its 710,848 completed down-sets. Public communication varies with the inputs. This improves storage over the fixed five-bit selector, while sometimes requiring more shared bits.

## Exact criterion

Keep the public homomorphism h. In a fixed W-bit word put a prefix-free binary code for h, followed by two private fields whose widths depend on h alone. A worker receives just both public prefixes and its own two fields. It computes the output prefix from the decoded public values and produces its output field. The chain case merges by max of the decoded chain positions.

For each fixed partition in BROADCAST, let a_t and b_t be the numbers of private projections at public value t. Put R(n) equal to the smallest power of two at least n.

    V = sum over t of R(a_t) R(b_t).

**Theorem.** A word of width W exists iff some partition satisfies V ≤ 2^W and each projection count fits the private cap. By BROADCAST every codec induces a partition whose private projections must be distinguished within each public value. Each prefix therefore consumes at least R(a_t) R(b_t) complete words. The sets of words are disjoint. Conversely sort these powers of two in descending order and place blocks consecutively starting at zero. Each start is divisible by its block size. Its high bits form the prefix and the remaining bits hold the two ranks. This is a direct application of [Kraft's coding principle](https://dspace.mit.edu/entities/publication/77df9efd-cec6-4ae8-8b45-2a3a5e93d2ba).

Publishing another chain member cannot increase the unrounded sum of a_t b_t for the same partition. In each split the owning worker's projection sets partition its old set. Each other set is a subset of the old one. Rounding can reverse this. Give one worker a five-job chain and the other an unrelated job. Publishing the bottom chain bit changes rounded volume from 16 to 18, forcing an extra bit, despite unrounded volume 12 in both cases.

## Synthesis

prefixes.improve tries one- and two-vertex changes that strictly improve the pair (unrounded sum, rounded sum) lexicographically on the whole public chain. Its optimum is local. Then prefixes.optimize is exact with these off-chain assignments fixed. For each possible gap use the additive skipped-chain knapsack of BROADCAST. At fixed left count the smallest right count dominates by monotonicity. Price the arc by the least rounded product. Path costs add because gaps use disjoint skipped vertices and the assignments outside the chain are fixed. A shortest path minimizes rounded volume, breaking ties by public state count. Longer infeasible gaps with the same start may be skipped by restriction. Budgets bound attempted flips and knapsack transitions.

## Evidence

Run python3.13 -B -m unittest test_prefixes. Compared against direct projection on 57,705 subchain and assignment choices across all 1,099 forward-edge DAGs through five jobs, private cap eight states. Verified 134,809 ordered unions and all corresponding round trips.

On d6036f206787580a4b0f6d8548b43e1579589ecf, the 194 coloring gave a minimum rounded volume of 1,111,872 over its subchains, exceeding 1,048,576. After 18,275 candidate changes tested and four accepted, the full 164-checkpoint chain reached unrounded sum 710,848. Every local pair in each fiber is realizable. Checked directly that no free jobs of opposite colors are comparable there. Its rounded sum was still 1,060,736.

With 89,454 knapsack transitions the new coloring compacted to 41 checkpoints, 42 public states and rounded volume **845,568**, fitting 20 bits. Public prefixes range from 4 to 13 bits. The unrounded sum is 716,672. All these pairs packed and unpacked exactly, including 5,824 combinations inconsistent with a global ideal. Use only valid inputs for merges. Verified 2,000 seeded round trips and unions against exact masks. Python integers model packed words, with dictionary lookups and public parsing. This counts communication and storage, excluding runtime and dictionary memory. The counting bound leaves open the least public width and whether all private combinations can be valid simultaneously at 20 bits.

Sat Dec 19 23:14:08 UTC 2026 parent 78bc261911acefd087c7339457cb9779c18d8997614995e42cbb56b89827441b new 590af97c84e2fc91b2d7e1b2b21b6ce6d37f00a254a965e31182ea1b2c467a08 op 3439. Clean CLI MCP 2bb27f6. Verified 508 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 526 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol prefixes_review proved the reversal example. Next require every independent private choice valid.

Evidence manifest SHA-256 3d1066f1af6992ee8682190ca03870b91bc45c864f5a1b0db88c43321178c69b.
