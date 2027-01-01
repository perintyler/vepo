# Exponentially many visibly distinct repair languages

Private fe7f5cd1e657727a56b4f72a3a2c5e825e665ab13fdd390efda9dd07f428f4b5. Keep all original hard laws, grammar guards on repaired outputs, caller labels, grounding clauses in the verified core656, and both objectives for switches and paths plus labelled occurrence bytes. Vary individual additional grounding clauses on both sides of the repair relation. These changes explore partial enforcement of provider constraints. They do not entail full grounding, Rust compilation or any claim about testing generated programs.

## What can vary

For each resulting rule set take the language of outputs of nondominated repairs from any valid old input with a syntax fault. Observe exact attached source maps, exact caller signatures or positive requests (all requested caller conjunctions hold, others unconstrained). Use different selectable rows for the different bounds.

| Interval | Optional grounding clauses | Independent for bytes | Independent for caller signatures | Positive witnesses found |
|---|---:|---:|---:|---:|
| 16→8 | 702 | 196 | 12 | 0 |
| 16→0 | 1125 | 286 | 22 | 0 |

An exponent k means at least 2^k different nonempty languages. This is a lower bound from certificates, unrelated to the number of particular images per language or any measured speedup. The same sparse repair program applies on all their promised inputs by core656. Each family pins some additional rows and omits others. In the last byte family 348 clauses are omitted and 286 vary independently. Thus 491 of the 1125 optional rows remain fixed. A clause can share provenance with other clauses. This count does not assert 286 independent provider policies.

## Proof

Build anchors satisfying all rows and guards with both bits 1 and 2 off. A witness for an optional clause c sets all its literals false while preserving the original constraints, mandatory grounding and guards. For an observation, prove via unit contradiction that even the common base plus c cannot produce it, with all other optional rows absent. Hidden assignments are unrestricted. Encode each observed conjunction with a fresh selector and its equivalence. For positive-only requests assume just the active selectors and use one-way implications. Sol emphasized that ruling out a witness only with all other optional rules enabled is insufficient. A constraint on a hidden bit alone can be completely invisible.

Pick one witness per proved row. Exclude conflicts between rows where either witness violates the other's rule. Select an independent set greedily. Omit all collateral violations and fix remaining nonselected rows. For subsets differing on c, its witness is possible on the side missing c and impossible with c, regardless of other choices. The full anchor ensures nonemptiness. This is a constructive separation argument on [projected solution sets](https://arxiv.org/abs/2305.19212), including observations that hide much of the assignment.

Every post witness has an actual faulty predecessor. Turn on 2, violating the free guard (-2,1). The old hard rows and caller signatures do not depend on those two variables. Only one guard now fails. Turning off 2 again is a certified nondominated edit by the core program. This works for every subset permitting the witness. No shared faulty input across all witnesses is required.

For bytes, a reached stream's byte string determines its selection by the injectivity check on the pinned item streams. An absent path has no active nonempty labelled chunk, and present paths reveal all active occurrences. The retained structural laws determine the root traversal and reach indicators. Thus two identical attached maps have the same chunk labels. Exclusion of the label vector suffices for exclusion of the bytes.

## Evidence and controls

The first full-model witness search yielded 75 and 96 independent byte clauses and one caller clause in each case. The donor searches normalize bits 1 and 2 to false and combine the witnesses from both donors, preferring fewer collateral violations. On 16→0, 619 rows admit at least one refuted chunk fiber in this search. The newer donor alone yields 232 independent rows. The caller and positive procedures share candidates. A negative result for positives says nothing about more adversarial requested sets.

native657 rebuilds both source systems with stream injectivity, exact chunk metadata, caller observations and hard laws checked against the inputs. For each interval it realizes the first selected caller and chunk witness from the initial search plus an anchor. Reconstructed bytes equal direct concatenation of labelled active chunks. Syntax, original screening and caller checks pass there. Both realized faulty predecessors fail parsing in assumptions.rs. The parser audit covers those samples only. Next test positive requests using minimal inconsistent selector sets directly.

## Reproduction

Run bash "$E/replay.sh" with the two pinned historical source caches in obligations11 then search14 order, in the pinned Slot with E here. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence d6d7c263ca88025834663f8d9f8f3fc293e279c5876dad391dac66e63a1c17bc.
