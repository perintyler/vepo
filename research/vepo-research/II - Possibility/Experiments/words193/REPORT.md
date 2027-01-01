# Shortest principal edit words to a syntax answer

Use the binary file groups and signed actions of navigator192 at 84164683a81bf8949dbe86906bcc79f8847ffde3902f2503857c3e8babb4ccfd. Each action costs one even if it changes many files. Given a legal source x, a legal target y and a mask m, require the final ideal to agree with y on m. Use all bits for exact targeting, or the read mask of a syntax observation to require precisely that answer. Each observed record and its outgoing calls then agree by induction. Pinned order_pairs.json and cached files, 16 pairs, both endpoint starts and 16 sampled legal targets plus opposite endpoint per direction, seed 193. Query workloads include the full CLI batch and one root maximizing number of essential groups, lowest identifier on ties.

## Compressing the plan search

Retain only maximal requested ones and minimal requested zeros. These imply the rest by legality. This specializes [regression planning](https://cdn.aaai.org/ocs/7291/7291-37832-1-PB.pdf#page=2) to idempotent, precondition-free overwrite actions. Each action writes some frontier literals correctly (R) and some incorrectly (D). It can be dropped whenever its correct effects are overwritten or empty. There is a direct action satisfying each frontier item without affecting another. Thus any action with only one surviving correct effect can be replaced by a direct fix at the end. A weaker move with fewer correct effects and more incorrect ones can always be replaced by the stronger.

For residual frontier M, start with the cost of direct fixes for all initially wrong bits there. For each candidate last action with at least two correct effects in M, compete with one plus the size of D intersect M plus the recursive cost on M outside R union D. Its active wrong effects need separate trailing fixes. Conversely that construction is valid for every candidate. This proves optimality by induction after delaying singleton repairs. Each residual is obtained by removing a union of multi-action supports, so at most 2^k states for k distinct surviving supports. A direct no-overwrite baseline solves the optimal cover restricted to D empty. On full ideals this is just the frontier count of errors.

Even height two can encode set cover. For each universe item create 2s+1 independent bottom copies and for each of s sets a top above exactly its incident copies. Seek all bottoms and no tops from empty, assuming the sets cover. At most 2s moves suffice. Every item needs a selected incident top import or too many direct fixes. Each selected top also needs a reset. Charge its last reset touching it. A single bottom reset could clear several such tops, but that bottom must be restored, and copies alone do not rule this out. For a sound hardness reduction use the partial mask of all bottoms only. A minimum plan then gives a cover of the same or smaller size by replacing each direct import by an incident set. No resets needed. This proves NP-hardness for partial targets. A full-target lower bound needs an additional argument.

## Evidence

|Target|Cases|Direct|Safe optimum|Unrestricted|Improved over safe|Residuals|
|---|---:|---:|---:|---:|---:|---:|
|Whole|544|6234|6234|6035|62|1372|
|CLI|544|5292|5288|5104|63|1203|
|One root|544|4546|4497|4371|45|980|

On 402 from mask 2147483647 to 591677632, 19 direct edits became eight by -11 -26 +7 +8 +12 +15 +19 +23. CLI agreement needed six and the singleton four. No gains on 174, an antichain. Gains are real in this action metric but modest overall. Both optimal and safe words replayed through explicit principal sets and matched requested observations. The first search interleaved singleton regressions. It hit the per-instance cap on the first real pair, retained in first.err. The revision under AMEND.md explored at most 24 residuals per real target and used 85680 action constructions, up to 54478 comparison checks and 7384 multi-action scans overall, excluding syntax compilation and observation costs recorded per pair in second.log. This comparison concerns work and action counts only. The stops occurred in different searches, so there is no measured elapsed speedup.

Both algorithms matched BFS on 16192 random tiny targets plus the three controls. Sol supplied the eight-element example where optimal words must alternate twice, audited in REVIEW.md. Positive-only cover or a single repair phase cannot be assumed.

From Slot with E this directory, bash "$E/replay.sh" with obligations11, search14, history118 and transfer139 cache paths. Stages exercised separately, script syntax checked, original capped run omitted. CPython version and evidence in adca5e235045b43446c4cf1b543eeefa0d4f287d9d4633086149081ed4da9541. Next compile distances for the entire Cartesian square of legal states using additive decision diagrams and target-independent macro supports.
