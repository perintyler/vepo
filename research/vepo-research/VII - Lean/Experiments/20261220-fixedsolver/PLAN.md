Sun Dec 20 06:31:49 UTC 2026
Combine the two stages for exact fixed pin minimization on arbitrary site lists. Predict exact minimum within allowed list and global optimum after successful search. Rival possible failure from early hit choices. Test adaptive separation and allowed-set failures.
Sol challenge and independent review. Deterministic small controls below one million explicit cases. Costs unknown.
Sun Dec 20 06:37:16 UTC 2026
Strengthen second stage. For a monotone success test, greedily extend a failing deletion set while preserving failure. Querying the complement of a maximal failure yields a minimal hitting obstruction. Search branches only on those remaining labels. Test empty obstruction, duplicate allowed labels, triangle, long odd cycles and switched-layer offsets. No universal constant bound on second-stage branching claimed.
Sun Dec 20 06:43:40 UTC 2026
The direct draft on Five.cs caused a long recursive score computation after small tests. Stopped two Lean stdin trial processes, preserved direct.py and direct.log. Replace score by certified fast in layers and final selection. Verify extensional equality and retry the identical instance with a bounded draft timeout.
