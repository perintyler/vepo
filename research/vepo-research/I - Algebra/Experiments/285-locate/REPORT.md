# Vacancy search with three budgets

A proposed insertion touches one path of n nonempty components. Decide whether a finite prefix-free tree has **no** comparable file. Use BULK's prebuilt leaf and integer count interface with arbitrary fresh child labels. Charge every probe in every batch, regardless of when rejection is apparent. A deterministic policy can adapt only between batches. This connects to [Brânzei, Paparas and Recker on search in rounds](https://arxiv.org/abs/2012.00738). Our task decides legality without locating an item, admits unbounded counts and includes a separate bound on the empty input.

## Capacity

Let D(q,r,s) be the maximum n for at most q probes, r positive rounds and s probes on the empty host, 0 ≤ s ≤ q. Zero capacity means no positive length fits. Write K(q,r) = D(q,r,q).

* D(q,1,s) = s.
* For r > 1 take the maximum of s and, for each 1 ≤ c ≤ min(s,q−1),

      D(q−c,r−1,s−c) + c K(q−c,r−1).

This is a constructive decision procedure. Integer count magnitudes beyond positivity are unnecessary. With r ≥ q ≥ 1, K = 2^(q−1) and D = K for s=q, otherwise K − 2^(q−s−1). Thus optimal worst depth is 1+ceil(log2 n). One empty probe can cost an extra worst-case probe. For fixed r and q≥1, K equals the largest product of r positive integers summing to q+r−1. Equalize factors up to one by transferring from larger to smaller whenever they differ by at least two. This follows by expanding the recurrence with s=q, where c+1 becomes the first factor and unused rounds supply ones. For the fully adaptive formula substitute by induction, or use one cut per batch as below.

## Proof

On a bounded-depth policy restrict to the empty input, one bad singleton strictly below the terminal, and a pair at each strict prefix i. A pair consists of a bad singleton exactly at i and a good singleton branching away just below i. All share the same file value. Only finitely many paths are queried on binary answer transcripts, so choose fresh branches avoiding them. Off-path probes then give no information. Count probes are threshold comparisons on these ordered levels. Only a leaf probe at i splits pair i.

Call each intact pair one item and the bad terminal singleton one item. For q≥1 the same unconstrained bound K applies to any remaining ordered list of intact pairs with at most one terminal item, even without the empty host or other surviving singletons. With one batch each pair needs its leaf probe. If a terminal coexists with a pair it also requires a count to separate it from the good member. The terminal on its own contributes at most one. With empty included and one batch, the whole batch costs at most s.

Induct on rounds. A first batch of m probes contains c count cuts and can break at most m−c pairs. The remaining items lie intact in at most c+1 blocks. If m=q no intact pair survives and a terminal coexisting with empty or any pair requires at least one count, giving the direct bound. Otherwise q−m≥1. The first block on the empty transcript admits at most D(q−m,r−1,s−m) items. Each other block admits at most K(q−m,r−1), which is at least one. For the unconstrained version use K throughout, including the first block. Replacing c by m in this upper bound pays for every broken pair. This yields exactly the displayed bound. The one-batch and induction arguments for the empty transcript apply to arbitrary subsets of ordered intact pairs with an optional last terminal. No contiguity assumption is needed.

For attainment split the possible conflict depths into a left block of the first capacity and c more blocks each of the second capacity, truncating to length n. Count at the first depth of each later nonempty block. A positive answer precludes any shallower file. A zero excludes the queried depth and everything deeper. Thus only the block selected by the last positive threshold, or the first block when none is positive, can contain a conflict, even on a many-file host. The first block can be empty. Recurse, charging the reduced empty allowance only on all-zero answers. A final batch checks each candidate by exact leaf, except that the terminal gets a count. A block without the terminal uses only leaves at that last step. For unlimited rounds take individual probes. Each step on the empty trace can peel off up to K(q−1,q−1) items when q>1, leaving the smaller constrained problem. At q=1 one item fits if s=1. Summation gives the closed forms.

## Verification and relevance

Run python3.13 -B -m unittest test_locate. A complete batch-choice oracle for the restricted inputs up to n=6 and q=4 visited 3,033 states with no discrepancy. Another 40,970 host and budget trials checked direct comparability, charged probes and batch counts. The first host generator mislabeled a descendant as harmless. The preserved diagnostic motivated computing the independent label directly.

Applying the single-target rule **separately** to the 432 touched Git paths (depths 1 to 7, pinned d6036f206787580a4b0f6d8548b43e1579589ecf) gives the following sums. Each path minimizes worst cost then empty cost, except the last row which reverses priorities.

| Rounds allowed | Sum of worst bounds | Empty probes |
|---|---:|---:|
| 1 | 1612 | 1612 |
| 2 | 1306 | 1160 |
| 3 | 1305 | 1056 |
| 4 with one empty probe required | 1728 | 432 |

The sum need not be attainable on a shared host. Even the best of these worst bounds exceeds BULK's 514 fixed probes when paths share answers. The decisive next problem is exact joint verification on a branching trie.

Sun Dec 20 04:31:29 UTC 2026 parent c208180b8ac6ce846b251d5bd1b809499304c677a7650fec5900b87a1a4478e2 new daf528b82762e7039777b762451153fd23cc99c1b7a37f26accbc8f0cf904c44 op 3586. Clean CLI MCP 2bb27f6. Verified 778 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 787 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol chains285 independently derived the unlimited-round envelope. Next investigate branching.

Evidence manifest SHA-256 42d64291d0d5cfed5d07a668540e55e37c87d3a4adae258fb6c0036762ff4687.
