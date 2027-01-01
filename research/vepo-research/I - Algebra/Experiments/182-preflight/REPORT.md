# What one extra report bit can buy

Use h disjoint blocks of n files in total. The first write of any file waits for all checks in its block. All checks are independent, including at intermediate interruptions. Later file-local work may revert. A tag must compose under union of completed ideals. Its bypass mask K may omit checks only if they already passed and must include all currently changed files. At the cut V with all checks completed and no writes, demand at least t bypassed checks. We count tests avoided by the recovery script, not the work of the original validation.

Write s for the number of singleton blocks. For 0 ≤ t ≤ n the minimum number of labels is

    min(2^n, 2^max(t,s) + 2^h − 2^s).

## Construction

Always remember the singleton tests. Select enough additional tests to reach t if needed. Until the first write in a nonsingleton block, record exactly the selected checks that passed. Afterwards retain the singleton tests and the nonempty subset of nonsingleton blocks where some first write completed. Bypass the remembered tests and all checks in the indicated blocks. The change of representation forgets other selected checks. Joining with any later-form report always uses the later form. Within each form use union. This is a homomorphism since each field describes the union of the histories. Alternatively encode all n tests and ignore writes. preflight.Preflight picks this option for full retention.

## Lower bound

Let f be an adequate union homomorphism, ordered by its join. Use singleton check ideals e_i and largest ideals J_i missing check i. Two different concepts of visibility matter.

1. A check bypassed at V must distinguish f(V) from f(V minus e_i). All subsets of the t bypassed checks have different tags. For a differing check join both with V minus e_i. This forces at least 2^t pure tags (realized by checks alone).
2. Call a check global if f(e_i) is not below f(J_i). Then every ideal containing this check is distinguished from every ideal omitting it. If i is not global, **every pure tag** is below f(J_i). An ideal carrying the first change of i with no revert cannot have any pure tag. Otherwise joining with J_i would hide a changed file against a missing test.

Suppose p singleton and q nonsingleton blocks are entirely global. For each nonempty subset of the remaining h−p−q blocks take all their first writes and prerequisites, and independently vary each test of the entirely global blocks. Different block choices conflict by a changed file versus missing check. The varied checks are globally distinguishable. All such tags are impure by point 2. This gives at least

    2^(p+2q) (2^(h−p−q) − 1)

additional tags. If q < h−s, this is at least 2^h − 2^s. For fixed q the expression is smallest at p=s. Then subtracting the claimed bound gives 2^s (2^q−1)(2^(h−s)−2^q−1) ≥ 0. If every nonsingleton block is global, vary their tests and use first writes or no checks for each singleton, obtaining 2^n tags. Independently there are always at least 2^h tags by choosing subsets of complete blocks. Combining these bounds proves the formula. In particular at t<n with any nonsingleton block the second expression is at most 2^n, since h≤n−1.

This uses the join semantics familiar from [state-based replicated data types](https://www.lip6.fr/Marc.Shapiro/papers/2011/Comprehensive-CRDTs-RR7506-2011-01.pdf). Here progress grows in the tag order even though the decoded bypass mask can lose checks. One cannot infer that validation evidence remains usable after merging.

## Checks

Run python3.13 -B -m unittest test_preflight. An independent oracle represents a union congruence by intersections of principal downset bounds. To force f(I) not below f(J), choose an ideal containing J but not all of I. Such an ideal exists in every valid protocol as the union of inputs mapped below f(J). Conversely the bits for failure of containment in chosen ideals merge by OR. Their image size equals the number of distinct intersections of chosen ideals, including the whole set. Use these separators for each principal change versus J_i and for V versus V minus e_i on requested tests. They suffice by the threshold argument, including at V. Minimize over the separators. All 130,959 candidate lists across eight block patterns through four files agreed after reducing requested sets by within-block symmetry. Checked masks and all merges on those ideals. A raw pilot hit its 200,000 limit.

On the equitable Git design of EQUITABLE.md, 432 files and 133 nonsingleton blocks, the minimum 133-bit report can bypass **zero** checks at V. With 134 bits one can bypass exactly 133 at best. With 135 bits the maximum is 134. Full reuse takes 432 bits. Replayed 28 cuts including all-tests-only and mixed prefixes at seven targets, checking merges and exact composed functions at d6036f206787580a4b0f6d8548b43e1579589ecf. The extra bit addresses a particular interruption. Once any write occurs the compact two-form implementation can immediately lose the entire extra preflight benefit.

Sat Dec 19 22:24:04 UTC 2026 parent 0a3eeab0c32e28c7fc06c5c84da2f8f12dbad24117b1a22455eb527aea0ec346 new c5405401915eb18027bf6f2aea8631b0eeaf6bfd25f0a0b678432743e7aec246 op 3416. Clean CLI MCP 2bb27f6. Verified 469 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 487 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol preflight_review verified sufficiency and identified overlap in the naive lower bound. The global distinction and separate meet-closure oracle address that gap. Next require persistent reuse after writes.

Evidence manifest SHA-256 bcf22de1469d58c0fe01fe28df2b539c32910da73c710f65100fd4373b9ef722.
