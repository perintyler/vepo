# Minimum row repairs

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 F05 with Computation's restricted acquisitions. Ask for the minimum number of additional row evaluations needed to recover full homogeneous rational width. Compare [Edmonds (1971), §10–12](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Edmonds1971.pdf#page=3) on matrix bases and greedy selection and [Las Vergnas (1999), p. 977](https://www.numdam.org/article/AIF_1999__49_3_973_0.pdf#page=6) on rank differences. Here predicates on arbitrary domains describe allowed rows, including empty and infinite sets. Classical existence statements do not supply a stopping oracle on such predicates. A row denotes one state and schedule pair when applied to acquisitions. This models experiment design, with no permission or method to invent Vepo outcomes. No priority claim. Costs unknown.

## Machine checked

In Shared.Schedule.Repair, p is the initial row predicate and q the allowed extras. Given a finite feature list fs, rows characterizes equality of restricted ranks on nested sets by implication of vanishing on the entire span. upper shows one added row can increase rank by at most one. raises proves equality exactly for a row distinguishing some spanned function vanishing on the previous rows. improve finds such a row whenever the union has higher rank.

minimal and saturate give exact price to reach the union rank, the rank difference. Among successful lists, optimality is equivalent to each addition having increased rank, equivalent by essentialLaw to each single positional deletion losing rank. For allowed lists terminal says success is equivalent to absence of another improving allowed row. Only when the union separates the span can full recovery be required. bound characterizes this stronger feasibility for every budget.

Sol emphasized that a finite unsuccessful search may miss an improving row. A fresh type review confirmed allowedness in terminal and noted minimal itself is a lower bound assuming rank equality. row_repair_control.py checked 1296 designs with a zero row and dependent third row, 1038 saturated lists and 288 minimal ones. It also checks repeated rows and Lean pullback values. These are exact algebraic controls.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3541 from d702a548091e122a6498a53d6d231b599c7b39ee33f5598ba071c666b7093939 to 8a9eff77993ba914f0c41720e003fbf854c7d9bbc118a7f05532f4859e352121. Sync and all 1221 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,047 modules and 4,501 named theorems. Overlapping counts propext 4273, Classical.choice 3898, Quot.sound 4073. 223 axiom-free. All three controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-repairrows/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/row_repair_control.py
    CHECK_CHANGED_FILES="$(vepo ls 8a9eff77993ba914f0c41720e003fbf854c7d9bbc118a7f05532f4859e352121 research/lean)" vepo check

Next test the same budget across all assignments.
