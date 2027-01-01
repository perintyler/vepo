# Sending a detailed report that can later be shortened

Use ATTACHED.md. Each recipient has a union-compatible report with monotone bypass. Order recipients from coarse to fine. A finer report must determine the coarser one without reopening the completed ideal. This is an exact finite analogue of [successive refinement](https://isl.stanford.edu/~cover/papers/transIT/0269equi.pdf), with a merge operation, arbitrary ordered recipients, and no probability distribution. Conversion may involve decoding and re-encoding. It need not be truncation of a bit string.

## Simultaneous normal form

Every family can be replaced without more labels or fewer bypassed checks at any ideal for any recipient. Let S_v contain check i when the tag f_v of that check alone is not below f_v(N_i), for N_i the largest ideal missing the check. Use the join order. Project at v onto

* the individual checks in S_v, and
* each introducing job whose group has a check outside S_u for some u coarser than or equal to v.

These coordinates are determined by the original report. Indeed a visible check is distinguished wherever it occurs by the threshold definition. If i is invisible, the largest ideal missing its introducing job j is N_i plus the singleton check, so has the same tag as N_i. Its mask cannot bypass i. By monotonicity no smaller ideal can either. Once j occurs, i must be bypassed by the initial change and monotonicity through any revert. Therefore the tag determines whether j occurred. Every finer recipient can determine that fact too.

Conversion on reachable labels preserves joins since both input and output respect union. Thus the visible sets are nested, and the listed projections are nested. Bypass present visible checks and files of present marked jobs. Omitted marks have their entire groups visible. This dominates the original masks. Every projected ideal occurs by downward closure. Hence the number of ideals of the indicated induced order gives the simultaneous minimum **for those visible sets**. Conversely the projections realize the specified visible sets, since a missing individual coordinate cannot distinguish the singleton from empty. More permissive objectives can change which sets to expose.

## Why retaining more need not refine

With one introducing job changing two files, the two-state coarse report tracks the job. A standalone full-check report has four states. It forgets whether the job happened after both checks. Supporting the coarse recipient as well requires five states. On h independent such groups the counts are 2^h, 4^h and 5^h. Thus conversion can require linearly many extra bits. In this example the coarse width itself forces the job-only view by PERSISTENT.md.

For canonical projections a conversion exists exactly when the target coordinates are contained in the source coordinates. If one is missing, the principal ideal of that element and the same ideal minus its maximum agree at the source and disagree at the target. grades.Grades constructs the required unions in topological order. Conversion is unranking, restriction and ranking. Every conversion commutes with merge.

## Checks

Run python3.13 -B -m unittest test_grades. Enumerated 301 meet-closed systems containing the top ideal over five tiny histories. These describe all union congruences by sending an ideal to the largest ideal in its class, equivalently the least closed superset. Filtered for valid bypass and checked 1,079 ordered compatible pairs by explicit projection and conversion.

For d6036f206787580a4b0f6d8548b43e1579589ecf the first 20 retained files admit an ordering meeting every optimal **standalone bit width** through 20 by a reverse subset search with 260 distinct queries. The original arbitrary order missed the six-check optimum. Any extension remains optimal in bits through 432 by FORCED.md. Take the remaining files in reverse introduction order with reverse path tie breaks. The chain below is required to reproduce the original job-only report.

| retained checks | standalone bits | convertible bits |
| ---: | ---: | ---: |
| 0 | 13 | 13 |
| 6 | 13 | 14 |
| 20 | 21 | 23 |
| 32 | 33 | 35 |
| 64 | 65 | 67 |
| 128 | 129 | 130 |
| 256 | 257 | 258 |
| 432 | 432 | 434 |

For each of 16 seeded interruption ideals converted the finest report to every recipient and checked all 128 exact recovery compositions. Tested 120 merge and conversion squares. The second column describes standalone designs, which cannot in general be converted. The last is exact for these requested sets and the fixed base report. It does not optimize the ordering for conversion cost.

Sat Dec 19 22:44:53 UTC 2026 parent 36a5cdda28c8722d3070d9d3a9dc91bf7d8fbbd5076cf21535d916f96c2f5836 new 686f4e2d779dafc046c3fbac18e3b06a89a9324745e894468aa199d51ced0379 op 3426. Clean CLI MCP 2bb27f6. Verified 487 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 505 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol grades_review confirmed simultaneous necessity and highlighted dependence on visible sets. Next find exact raw-prefix wire layouts.

Evidence manifest SHA-256 c8cbc4f2a1840f4657cabbf5c663ff9e817ca25bac26ecae2a9b18f0cb2f1f3f.
