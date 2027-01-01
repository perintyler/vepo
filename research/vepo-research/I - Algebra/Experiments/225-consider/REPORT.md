# A canonical form for finite languages of schedules

Work over total orders of the same finite set of distinct events. Write L(P) for all linear extensions of a partial order P. A list of partial orders denotes their union of languages. Its canonical representation consists of **all** inclusion-maximal L(Q) inside that union, equivalently all sufficient Q minimal by relation inclusion. Every accepted total order is in some such set. A relation absent in P can be reversed in some extension, so these sets determine their orders. Two inputs describe the same schedules exactly when the canonical families agree up to permutation.

Compare [Heath and Nema on the poset cover problem](https://courses.cs.vt.edu/cs5974/Fall2022/Resources/HeathPapers/HeathNema_OJDM_2013.pdf). Their work considers covering explicit orders and finding partial covers. Here the input may already be compressed. We want every maximal partial cover, even if some are redundant in a smallest union.

## Binary rule

Take known sufficient orders A and B. Every linear extension of Q satisfies A or B iff for each cover x < y of A and each cover u < v of B at least one of these holds in Q.

1. x < y
2. u < v
3. x ≤ v and u ≤ y

Indeed a common violation imposes y < x and v < u. Adding both is impossible precisely when a cycle uses one or both new edges. The cross conditions include equality for shared endpoints. Checking pairs suffices by distributing the two conjunctions of covers.

Start Q at the intersection of A and B. Every relation there must hold in any sufficient order for the pair. At a failed test branch on the three alternatives, closing transitively and discarding cycles. Every solution extends a branch. Every step strictly adds a relation. Keep a result unless already subsumed by a weaker sufficient order, and remove all stronger orders it subsumes. The third alternative matters. For independent a,b,c,d the language a < b OR c < d also has the maximal partial cover a < d AND c < b.

## Completeness of saturation

Apply this rule until no new unsubsumed result remains. The upward closure of the known family under adding relations grows strictly at each insertion, so the finite search terminates. Removed orders retain weaker representatives. At termination every pair of surviving orders has been processed together.

Claim every sufficient Q contains a surviving order. Induct on its number of incomparable pairs. A total order in the language extends some input order. Otherwise choose an incomparable pair and form the two children by imposing either orientation. Both have fewer incomparable pairs. By induction each contains a surviving order. Every extension of Q extends one of the children, so Q is sufficient for the union of those two surviving orders. The binary rule found a weaker representative or pruned by one. This proves the claim and canonicity.

consider.Maximal implements this bounded saturation. Exponential families and branching are possible. The node limit excludes pair queue storage and comparisons. No minimum-cardinality claim follows.

## Adaptive scheduling application

At a price budget, ANTICHAIN gives minimal posets for robust fixed grouping. Their union is **exactly** the total orders with online price within budget. Every such order has an interval grouping and is itself a refinement making that grouping robust. Saturation therefore gives all minimal refinements guaranteeing the price while allowing the grouping to depend on the realized interleaving.

For independent sender jobs a,b,c and three receiver jobs with parent pairs ab,bc,ca, every order pays twice. A fixed two-group design must combine a pair of targets, which requires their common parent to be last of the three. The three minimal fixed designs saturate to the original order with no extra constraints. This distinguishes the quantifiers on grouping and schedule.

## Evidence

Run python3.13 -B -m unittest test_consider. For all 64 languages on three jobs and 101 seeded or complete languages on four jobs, including empty and full cases across the panel, enumerated all partial orders and compared maximal extension sets directly. All answers matched, with 188,592 candidate comparisons counted before short-circuiting and 43,420 saturation calls cumulatively.

On the 249 jobs of d6036f206787580a4b0f6d8548b43e1579589ecf use the globally minimum prices in STUCK. **No additional maximal orders** appeared in any panel. Hence the optimal depths and pair losses in ANTICHAIN hold even for adaptive grouping. Replayed one representative for each reported depth and pair point. These guarantees are for the original readiness model with stricter scheduling and exact guarded-plan equality, without claims for arbitrary merge semantics.

| teams | assignment | minimum price | maximal orders | binary pairs | search nodes |
| ---: | --- | ---: | ---: | ---: | ---: |
| 2 | bands | 3 | 1 | 0 | 0 |
| 2 | random | 104 | 8 | 28 | 298 |
| 4 | bands | 12 | 1 | 0 | 0 |
| 4 | random | 188 | 16 | 120 | 1436 |
| 8 | bands | 22 | 4 | 6 | 35 |
| 8 | random | 235 | 8 | 28 | 220 |
| 16 | bands | 44 | 4 | 6 | 34 |
| 16 | random | 263 | 2 | 1 | 4 |

Sun Dec 20 00:59:20 UTC 2026 parent ca241dd6e7c5a576bfcee2d1a3080388b5ad278b254c2032943e18ece72ff775 new 02644b56db92d03d66014c7ef2f3fb83231bf20b4b5cba7194d5e08f8a51d77a op 3491. Clean CLI MCP 2bb27f6. Verified 598 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 619 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol consider_review confirmed pair rule and saturation. Next find minimum job subset whose relative order suffices to force all optimal behavior.

Evidence manifest SHA-256 a85eb2281ed90583c98157b206398692442717a3164bc25c2d03864ab82778f0.
