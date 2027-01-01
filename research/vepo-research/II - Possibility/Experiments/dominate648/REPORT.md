# Certifying all repair costs by dominance

Private 2dfc8658b16c7eb98994bafdddcc371ac2f2505780fa79af347a067b42f1387a. For each old Boolean assignment satisfying F, restore all guards G, retain the truth of every caller conjunction D, minimize jointly the number of toggles, distinct paths with a changed chunk occurrence and sum of sizes of changed occurrences. Sizes are nonnegative, occurrences labelled, identical content may be charged twice. Assumes full switches including any constrained gates count. Return exact nondominated triples and a witness per triple, including an empty answer if impossible. No build or shortest textual edit claim.

## Universal certificate

Use only the input constraints, conjunctions and weighted occurrences. Partition by exact guard failure pattern. In one part the old constraints are F plus passing guards and units falsifying each failed guard. Any repair hits every failed guard with flipped variables, hence extends some inclusion-minimal transversal H. Compare [Reiter on minimal hits](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf) and [multiobjective networks](https://arxiv.org/abs/1802.08637). The additional step here certifies whole classes of extensions against universal repairs even with conditional activation costs.

Propagate facts X on the old side and facts Y from F+G with the flips of H on the new side. Optionally rule out individual old forced signs by unit refutation on the new side. M is the subset forced opposite, so every repair in this class extends M. Evaluate M by toggling just these bits. To certify feasibility for the whole part, refute each possible hard row failure and caller change on old inputs. Untouched old clauses and passing guards stay true and every failed guard intersects M. A touched conjunction can only change by being active before or after, never both. Inconclusive refutations generate explicit failure cases. Universally valid masks supply upper bounds from their size, all paths and occurrences they might change. Retain every such mask.

For any subclasses with propagated X,Y, bound cost below by forced differences, paths and occurrences forced to change. Additionally, for any unsatisfied-by-facts old clause, each possible satisfying literal may force an extra old occurrence on that is forced off in Y. Take the heaviest extra such occurrence per literal, zero if none, minimum over literals and maximum over clauses. This adds at most one occurrence, disjoint from certain changes. A universal upper bound weakly below this lower bound covers the subclass, including ties in the objective.

Otherwise require that every possible activation by M persists in Y. A deactivation persists because a changed factor stays off. Thus when feasible, M dominates all proper extensions. For each possible failure condition, strengthen X accordingly and require a satisfying literal of the failed row in Y, one case per literal. A newly active caller must lose a factor. A lost active caller has a mandatory flipped factor, precluding any solution in that class. Cover each surviving case by universal dominance, otherwise decline. Query by testing retained masks on the concrete input and removing dominated results. This proves coverage pointwise without constructing the old models or pairs. The number of patterns and minimal hits can both grow exponentially. We cap guard count at ten and work by metric.

## Evidence

All ten Vepo formulas certified, with at most 64 retained regions, 95 total candidate masks across regions and 16 masks in one region per theory. Largest scan charge 30,427,274 and up to 1,841,502 packed lane charges. A query currently scans the input for each candidate. These are operation counts, independent of how many models are represented. All 151 witnesses agreed with pareto647, including the native case and 134 star comparisons against local subset search. Refusal counts were 2 without failed literal probing, 4 without failure refinement and 0 without the extra occurrence bound. Grounding supplied useful implications here. These intervals overlap and share structure.

Sol supplied the activation counterexample. Starting at x=y=0 with guard x and one unit chunk x AND NOT y, toggling x costs (1,1,1) and both cost (2,0,0). The certificate declines. On 1200 seeded five-variable theories it declined 649 including 361 with solutions for every old model. Among 551 certified theories 45 had empty old domains. The first query implementation incorrectly asserted nonempty output on an infeasible instance. See AMEND.md and tiny.err. The corrected implementation agrees on every triple for all 7711 certified inputs, including 320 impossible and six with two tradeoffs. Next replace abstention with conditional expansion of conflicts and activation reversals.

## Reproduction

Run bash "$E/replay.sh" in the pinned Slot with E here. Original compiler used for main and ablations, identical compiler with empty-query correction for check and witness. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence a81420b5afefede8510fcf65c31a9893c59f895117f707891b015a76738d4be6.
