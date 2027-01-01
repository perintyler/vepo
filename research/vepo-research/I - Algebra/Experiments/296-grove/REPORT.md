# Exact three-round summaries at a wide directory

Use combined3(paths) for the three-round POOLED cost vectors, or profile3 on one CANOPY tree. This solver collapses the cross-product of branches directly beneath a wide root. It enumerates prunings inside each branch and can abstain on an unproved root bound. It does not construct full executable plans. POOLED already executes plans for the standalone optimum on pinned Git.

## Composition

Represent a two-round plan by first counts k, total on zero e and maximum total with any positive first answer a. Use negative infinity if impossible. Disjoint sums of the first two coordinates are ordinary addition. Combine positive prices by max(a+max(f,b),e+b) for the second pair f,b. These operations and parent attachment are TWOWAVE. Keep componentwise minima.

For an ordinary remaining tree let w be its minimum two-round worst and tight mean that every optimal plan has e=w. Absence has cost zero and is tight. When attaching a root its w equals the sum of child w plus one iff every child is tight. In fact without counting the root a second-batch leaf test is needed precisely on the all-zero response. Thus attaining the sum requires optimal children and at least one strict empty saving. Testing the root in the first batch cannot improve on this. Large fixed root totals padded by spare files preserve the full difficulty of all children and the initial count costs one. Sol grove296 checked the combination formula and flagged the distinction from conditioning on specific small totals.

For a root unqueried in the first of three batches, choose one CANOPY first summary inside each child. Store

* first counts k, all-zero residual two-round optimum w and tight bit, positive maximum remaining cost a
* one possible independent two-round triple on that same residual for the designated continuation.

Sum k and w, multiply tight bits, and merge a with the same positive-price rule using the w coordinates in place of e. The second triple folds by the ordinary two-round operation. At the end add the tight bit to w, giving first price k+max(a,w+tight). Apply TWOWAVE attachment to the triple and add k to its worst and empty costs to complete the profile. In particular, the optimal response used to bound first price need not match the designated continuation. All maps are monotone and dominated partial tuples can be dropped. This is a concrete instance of [tree dynamic programming with equivalent partial solutions](https://drops.dagstuhl.de/storage/00lipics/lipics-vol204-esa2021/LIPIcs.ESA.2021.80/LIPIcs.ESA.2021.80.pdf).

For a root counted initially, direct root-only price U is one plus the maximum of the singleton two-round cost and the ordinary child two-round sum. The resulting later coordinates are one. The singleton partition uses TRIWAVE, with an easy upper shortcut when counting all nonterminal children, then directly checking the unique positive one or the root and terminal children, already fits the child sum. Every initial batch including the root costs at least L = one plus the sum of three-round child optima by the padded product adversary. If U=L stop. Otherwise test the root with one additional count. Attaining L with two counts covers all larger initial sets, since those later coordinates are at least their first batch size. If this fails, a star has no possible extra count. For other shapes below 25 nodes use CANOPY enumeration. Otherwise abstain. The first pilot abstained unnecessarily on a star, motivating this correction.

Any root-uncounted row with first coordinate at least U is dominated. During a partial merge, k+max(w,a) is a lower bound before root attachment and independent unmerged children add their three-round optima. Drop rows when that bound reaches U.

## Evidence

Run python3.13 -B -m unittest test_grove. Every profile matched CANOPY on 486 unordered rooted shapes through nine nodes. All 18 components of the pinned d6036f206787580a4b0f6d8548b43e1579589ecf support compiled. The raw pruning count at the largest root is 41,769,001 by one plus the product of branch counts (counting distinguishable positions before symmetry). Across all roots the merge examined 11,728 pairs of retained seven-coordinate tuples before the bound. Those counts exclude within-branch enumeration, two-round computations and dominance comparisons.

The combined three-round profile has **89** irreducible vectors under arbitrary independent validation, across just three distinct standalone Pareto outcomes. Their representative triples are (499,492,20), (500,495,19), (501,499,18). The first price ranges from 499 through 508. For each vector, removing it changed its EXPOSE parity test and TOTALGATE gave matching symbolic prices. The latter generic tests range from 82,667 to 2,798,220 input bits. This proves relevance to general contexts in the oracle model. Next determine how much survives when future clients can add only independent directory checks.

Sun Dec 20 05:23:57 UTC 2026 parent 0f67ef787de4d3780405b6f8c11a1619ca9cb70e6ab02b26da8de6e75ad482ed new 0278cdfadff54a1b1955d01fb73eb53b2a93026dc8cce8cefaf20216d15cbfa2 op 3601. Clean CLI MCP 2bb27f6. Verified 811 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 809 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol grove296 checked the child sum rule. Star pilot abstention resolved. Next quotient under trie-only extensions.

Evidence manifest SHA-256 5c621d7e791093a2bfd50cdc2ef3af2fbb09cb1efcf8d52f09544c50a4c7ba45.
