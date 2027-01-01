# Compute the uniform repair cost with infinitely many states

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 F05 with Computation's restricted acquisitions. Ask for the minimum number of additional row evaluations needed to recover full homogeneous rational width. Compare [Edmonds (1971), §10–12](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Edmonds1971.pdf#page=3) on matrix bases and greedy selection and [Las Vergnas (1999), p. 977](https://www.numdam.org/article/AIF_1999__49_3_973_0.pdf#page=6) on rank differences. Here predicates on arbitrary domains describe allowed rows, including empty and infinite sets. Classical existence statements do not supply a stopping oracle on such predicates. A row denotes one state and schedule pair when applied to acquisitions. This models experiment design, with no permission or method to invent Vepo outcomes. No priority claim. Costs unknown.

## Machine checked

Shared.Schedule.Repair.Local.finiteLaw. Fix a nonempty finite readiness mask list on S. Group tests and flags as in RepairPrice. A finite repair exists iff every assignment preserves rank on the union of original and allowed pairs and only finitely many states lose linear mask rank on the original pairs. bounded identifies that last condition alone with uniformly bounded assignment gaps.

For any duplicate-free finite list covering the deficient states, exactCost gives the minimum under joint availability. Sum full mask rank minus restricted mask rank at those states. Add one exactly if X is inhabited, truth lies outside the global mask span, and at every state the restricted truth lies in the local mask span. surcharge proves the last criterion. maxCost realizes the same quantity as the largest gap among all test assignments, even if the available repairs are inadequate.

The general proof in priceLaw allows different rational feature lists per state. slice partitions a finite repair, and patches joins finite local choices. anchorCost lets one state require a larger list instead. Minimize the additional gap over anchors that can attain that larger rank on the union. For the single extra constant column, if any state has no surcharge then successful local restoration also restores the larger span there. This justifies omitting the eligibility check in the surcharge formula.

Sol found the general anchor cost independently and supplied one-mask examples. With one state, one identity mask on two schedules, starting empty costs two and starting with only the false row costs one despite the same linear deficit. Fresh Sol reviewed all conclusions. On natural-number states and the same mask, dispersed proves unbounded losses with no original pairs. onePair proves exact price one if just the true schedule is observed everywhere and all pairs are available. local_repair_control.py checked all 4096 two-state designs, 2187 feasible, the two small controls and finite truncations through 16 states. These examples are mathematical.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3541 from d702a548091e122a6498a53d6d231b599c7b39ee33f5598ba071c666b7093939 to 8a9eff77993ba914f0c41720e003fbf854c7d9bbc118a7f05532f4859e352121. Sync and all 1221 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,047 modules and 4,501 named theorems. Overlapping counts propext 4273, Classical.choice 3898, Quot.sound 4073. 223 axiom-free. All three controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-infiniteprice/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/local_repair_control.py
    CHECK_CHANGED_FILES="$(vepo ls 8a9eff77993ba914f0c41720e003fbf854c7d9bbc118a7f05532f4859e352121 research/lean)" vepo check

Next investigate the marginal occupancy question at the end of Round 16 Foundations.
