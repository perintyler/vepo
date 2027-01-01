# Trial log

The proposed check moves one change earlier while preserving the order of the rest. Compare the resulting safe boundaries against an independent small exhaustive search, including an intermediate where the final state passes. Probe incomplete evidence and a case where enforcing original order costs an extra change. All examples are constructed. No timing or candidate builds.

Plan before coding: insist on one standalone target and a constructed two-change limit per landing. Compute reachable prefixes before the insertion and reachable suffixes afterwards from the gaps between usable cuts. Use a receipt format migration where one early reader has a late adapter. Independently enumerate cut masks for four changes, varying pass, fail and missing evidence. Check the same decision after raising the limit and after relaxing the order.

Observed: trial.py replayed all three proposed plans. The first standalone pass after 4 left invalid mail cuts after 6 and 7 and a replay failure after 15. Moving 7 ahead of 6 recovered the early move under cap 2. Hiding one result separated proven from possible by one place. The independent oracle matched on all 58,320 cases, including impossible plans and uncertain endpoints. evidence.txt contains both runs. No product behavior was measured.
