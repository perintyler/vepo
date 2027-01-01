# Joint worst-case budgets for native saved report acquisition

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same snapshot114 promise including the call allowance r+k under r distinct losses. [Cascading feedback](https://bkveton.com/docs/nips2015a.pdf) reveals a readable prefix on failure but its payloads must still be acquired. Goal here is the lowest possible maximum logical attempts given a hard submission cap, for deterministic exact gathering of every path record or its failure in one stable snapshot.

## Recurrence

State (u,h,d,k,B) with u unknown paths, h certified readable but unresolved, d remaining losses permitted, k successes permitted and B remaining excess submitted positions beyond compulsory unresolved records. Put V equal to minimum worst-case future attempts beyond that same baseline. Reject negative budget or no success available with unresolved work. Empty remaining work costs zero. If no loss possible, finish with one query.

Choose a unknowns followed by c certified records, including certified-only actions and excluding the empty action. An interleaving is weakly dominated by keeping the same unknown order and moving certified paths after them. This reduces or preserves the failed prefix and preserves every state and submitted cost. Previously acquired healthy records may be simulated. To simulate a query ending at a previously acquired failure, query just the unresolved prefix. This can give additional useful records. Its success consumes a call that the unproductive repeat failure would also have consumed.

On success take V(u−a,h−c,d,k−1,B). Failure at unknown j contributes

    j−1 + V(u−j,h+j−1,d−1,k,B−a−c+1).

Minimize the maximum over these branches. This is exact by conditioning on the first query. Every branch remains consistent with a fixed assignment and independent payloads. Sol's challenge also derives a closed one-loss condition. Trying to postpone all certified records until one success remains is unsafe. Initial (7,0,3,2,6) has optimum three extra attempts but postponement needs four. Sol independently gives a ten-record separation. Testing only endpoint failures agreed on the fresh states checked but remains unproved. The scalar Lipschitz proof from attempt115 cannot transfer unchanged. With eight unresolved, d=2,k=2,B=3, as u increases from 0 to 3, V goes 0,0,0,2.

## Implementation and physical controls

Two independent fixtures in installed clean 2bb27f6, full pins and exact executable in test logs. Same seven paths, two malformed, 64 allowed absence masks, shared Git prerequisite loss and restoration, ten independent outputs per snapshot as snapshot114. The client uses known registration and current native responses, no direct storage probes or historical outcome data. Every field agreed with native on all five strategies and selected separate fresh controls. Measured per main 64-snapshot grid, before shared-loss and restoration.

| policy | calls | submitted | logical attempts | worst submitted | worst attempts |
|---|---:|---:|---:|---:|---:|
| singleton | 448 | 448 | 448 | 7 | 7 |
| all, certified last | 218 | 1246 | 644 | 22 | 13 |
| fixed 3+4, certified last | 281 | 790 | 568 | 14 | 12 |
| submission DP, reorder within batch | 278 | 753 | 554 | 13 | 11 |
| joint DP | 272 | 749 | 545 | 13 | 10 |

The joint policy attains both individual minimax values here with at most r+2 calls. Each stream parsed seven files. Reordering only within the chosen batch explains why the submission-DP variant differs from snapshot114's global stable partition. Equal worst-case submissions can coexist with different total submissions. Logical attempts are inferred from the observed first failed index. They do not count physical filesystem operations. The joint solver paid 250 cached states and 608 candidate/branch steps per fixture in addition to online dispatch. Charging execution and planning together could change the preferred strategy.

Python 3.13.12. Run python3.13 -B test.py and probe.py. Compare against attempt115's unrestricted interleaving DP at and just below Pareto budgets through n=8, then check minimum submission caps through n=11. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload.json" with a new private directory and bind61 helper L. Repeat independently. 104 Vepo launches and 2242 total syntax requests with 5844 path occurrences per pass. All fixture files restored. Next decide whether the joint failure scan is reducible and seek a scalable schedule.
Evidence manifest SHA-256 1911ee7c82674a30e77769a9de849c717371e0b45f14d441f50f547eeb37f08c.
