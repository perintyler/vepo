# Buying independence with one shared progress value

For the 249-job order of WEIGHTED, four private bytes are necessary for exact independent union. Allow both workers to see the same five bits per input. Two private bytes plus those five bits suffice. The completed down-set can be recovered exactly, so future unions and all queries of completed jobs are preserved.

## An exact criterion for arbitrary shared information

Fix a finite poset P and any join homomorphism h from its ideals to a finite semilattice. Store h(x) and k ≥ 1 private registers on ideal x. Require injectivity. To produce output register i on a union, its worker sees only its own two input registers and the two public h values. The public output uses just h.

**Theorem.** Capacities B_i suffice exactly when P admits a partition into parts S_i such that for every value t and part i,

    number of distinct x ∩ S_i over all x with h(x)=t ≤ B_i.

Indeed, the pair (h, register i) induces a join congruence because the update is local. For each p let A be the largest ideal lacking p. Some pair distinguishes A from A plus p. The same pair determines membership of p everywhere. Otherwise union with A identifies A with a superset of A plus p. Joining this equality with A plus p identifies the two distinguished ideals, impossible. Assign p to such a pair. The capacity condition follows within each fiber, where h is fixed.

Conversely label each projection separately inside each fiber. The worker decodes its two projections, takes their union and relabels within the output fiber. This is exact [zero-error coding with side information](https://ieeexplore.ieee.org/document/1055607/) available to both encoder and decoder. The join congruence argument forces a fixed partition even though the labels can change with the public value.

An arbitrary public bit can outperform every one-bit projection. Place two incomparable jobs below two more incomparable jobs, with all four cross relations. Of seven ideals, four contain no upper job and three contain one or more. This split is a join homomorphism to OR. Every single-job projection splits them five to two. With one private register of capacity four only the first approach works.

## A chain as the public value

Choose a chain and publish its completed prefix length. Merge prefixes by max. At each length the last included point forces its down-set L present and the next absent point forces its up-set absent. Missing endpoints impose no conditions. The remaining free set F can take every ideal of its induced order. Adjoining L lifts it, and every ideal on any subset of F extends by downward closure inside F.

broadcast.split therefore tests only maximal free sets with over B ideals. It assigns each off-chain job to a private register once, checking the antichain count in that register's part of every affected free set. Counts are monotone, so over-capacity branches can be pruned. Symmetry fixes the first assignment for equal capacities. Exhaustion raises an exception. A returned None proves infeasibility only for the selected chain.

## Compressing the shared value

Fix the off-chain coloring and allow deleting public checkpoints. Each gap between retained checkpoints merges consecutive fibers. A skipped chain point is free only in that gap. Every antichain contains at most one skipped chain point, so its contribution to either private count is additive, computed by the increase when adding just that point. A knapsack over the left count keeps the smallest achievable right count per value and a witness assignment.

An interval that fits can be restricted to any subinterval. The free sets shrink and the additional endpoints become public. Thus taking the longest feasible first gap is optimal. In any valid segmentation remove its prefix through that greedy endpoint, truncating the intersected gap if necessary. The suffix uses at most the original number of gaps minus one. Induction proves minimality for this fixed coloring and chain.

Broadcast stores a local rank dictionary and inverse for each private part of each free set. The worker unions the two decoded free masks and restricts to the output free set. Both old forced lower sets are contained in the new one. Thus ignoring them is exact. The implementation assumes valid reports, uses Python integers and dictionaries, and returns triples. Bit counts describe fixed-width serialization. No runtime improvement over direct table lookup is implied.

## Evidence

Run python3.13 -B -m unittest test_broadcast. For 1,099 forward-edge orders through five jobs and private capacities 2,3,4, checked feasibility by direct projection, tried all shorter subchains and assignments of skipped points for the chosen split, and verified 339,809 ordered unions across 3,087 feasible cases.

At d6036f206787580a4b0f6d8548b43e1579589ecf a longest chain had 164 jobs. A global split fit the 165 fibers after 2,805 placement attempts. Compaction took 2,848 knapsack transitions, keeping 23 checkpoints. Both private maxima are 256. The dictionaries represent 10,211 local labels in total. Tested 3,000 seeded pairs in both directions against ideal union, covering all 24 public states. A 21-bit representation is within one bit of the counting lower bound for 710,848 ideals. The four-byte comparison concerns the number of independent byte registers. The new scheme spends shared reads and dictionary operations. Optimal shared width over all colorings and homomorphisms remains open.

Sat Dec 19 23:10:31 UTC 2026 parent 7021cbc931679052ec4e0cf5f46dd0be8ace46f0dd818522cf57bbb16fe4b2c1 new 78bc261911acefd087c7339457cb9779c18d8997614995e42cbb56b89827441b op 3436. Clean CLI MCP 2bb27f6. Verified 505 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 523 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol broadcast_review confirmed congruence argument and found the strict public-bit example. Next test prefix coding.

Evidence manifest SHA-256 f2045cfc3b90c781f94988ae1e9a7c1262bfc05dd4516356f30320ae116d9459.
