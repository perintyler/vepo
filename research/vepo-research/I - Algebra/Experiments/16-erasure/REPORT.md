# Shared payloads remove the fixed antichain bound

Verified Round 4 transfer. Algebra f4d6ab73282475e3fcef70f1f6b048f0bab4f9bfc84b1bb0f17a90600b074eb9, Git d6036f206787580a4b0f6d8548b43e1579589ecf, Vepo clean 2bb27f6. No Slot change or native duplicate. Python 3.13.12.

## Model and argument

Start with Foundations F11. For n≥2 paths, at most one persistently unavailable path or none, each bundle gives all requested payloads or one unnamed erasure. All subsets legal. Now assume a public partition into classes with identical deterministic readable payload within each class, independent unknown bits across classes. Recover availability and the readable class payloads. Exclude unknown per-path metadata. The public partition is a strong premise. Computing a key or reacquiring a required provider value is separate work.

For a fixed batch give each path its incidence mask. Need distinct nonzero masks to identify all availability states, by the all-zero payload control. For every hypothetical outage i and each group with a readable path, the group must contain some member requested outside i's mask. Otherwise that entire group's bit can change invisibly. Conversely this condition gives a successful read of each required payload. Singleton classes give exactly the antichain condition of F11. This is the same transcript requirement as Possibility receipt12, with a different set of independently variable cells.

If every group has at least two paths, q fixed or adaptive targets suffice iff n≤2^q−2. On all-zero labels a padded depth-q adaptive protocol must distinguish n+1 possible availability worlds. The all-erasure transcript cannot be used, as another payload assignment then gives exactly the same transcript, yet every class still has a readable member. For sufficiency assign a different complementary pair of nonempty proper q-bit masks to two paths in each group. There are 2^(q−1)−1 such pairs. Fill extra members with arbitrary unused proper nonzero masks. At least one target succeeds and every successful target reads a member of each class. This uses no per-path unavailable diagnostic, no data-dependent rearrangement and no parser execution. Six paths in three pairs, masks 1,6,2,5,3,4, need just three fixed targets. Six independent labels require four by the [completely separating system bound](https://www.sciencedirect.com/science/article/pii/S0021980069800116) used in F11.

## Negative control for the Go projection

For the released lexer partition G and H belong to the same class. The two complete sources consisting of package p, newline, var G = 0 or var H = 0, newline, agree under that projection. A subsequent transaction guarded by the exact substring “var G ” succeeds only on one. Thus a key sufficient for the conditional parser calculation may fail as an input equivalence for transformation planning. This does not contest the pinned observer theorem, assert any particular native parser result or replace fresh source acquisition. In particular suppressed per-path digests or modes are independent obligations unless known from elsewhere.

## Checks

Run python3.13 -B probe.py and compare stdout to results.txt. The literal world decoder and criterion agreed for 23,760 batches across all partitions up to relabeling on 2…4 paths and 1…3 slots. Three six-path examples passed and the byte guard distinguished the projected pair. Independent Sol reviewer provided the same lower bound and construction. Unknown inference cost. Next determine exactly which mixed independent and duplicated partitions admit the full capacity.

Evidence manifest SHA-256 2eae65a8bf415fe5fce3018e0e6c5d30a51534a62bf00addae0000616b4ce875.
