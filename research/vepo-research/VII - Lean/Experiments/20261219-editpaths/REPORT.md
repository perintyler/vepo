# Shortest single-cell routes through a history class

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Edits.Same instantiates Round 2 substitution on Data.row, a table of optional natural distances on a fixed input and target rectangle. The earlier Duel.history equivalence gives exactly visible reach and the least total and lexical ID for every visible word of length at least two, including repetitions and absent outcomes. Mark uses Cells.Used for a cell appearing in a winning word at its winning target. Stable means all marked entries agree. Step requires substitution and changes exactly one cell within the box. Walk allows any finite sequence of such changes, including revisits, temporary values, insertions and deletions. Final and intermediate values outside the box are immaterial.

* Edits.characterization proves that a route exists iff Same and Stable. Thus among equivalent tables the connected components are precisely the fibers of the marked values. By Mixture.share and stableLaw this also characterizes existence of a common equivalent worsening in the bounded row setting.
* Edits.correct constructs a shortest route when plan succeeds. Every prefix installed from the destination table is equivalent to the source. The full patch agrees with the destination. Every path has length at least the number of distinct differing cells and the returned list has exactly that length. Edits.noPath proves failure iff there is no path. Both executable claims require Correct q, with Guarded.localQuery the checked instance. The structural equivalence is independent of a query implementation.

Every one-cell edit is a delay in one direction, counting absence as infinity. A delay preserving all answers fixes marked cells. Marking itself is invariant, so detours cannot help. Conversely do all the increases and deletions, then all decreases and insertions. The first part only delays the source, the second read backwards only delays the destination. Each partial delay preserves visible reach because each cell comes from one endpoint. Hidden eligibility can change. Fixed winning costs keep those partial delays harmless. The meeting point is the cellwise worse of the endpoints. Duplicated labels are counted once.

## Independent checks and limits

Compare [Mouawad et al. on shortest reconfiguration paths](https://arxiv.org/pdf/1404.3801), especially Hamming distances in Boolean solution graphs. Here adjacency permits an arbitrary replacement in one optional natural entry, with infinitely many values and constraints from all words. The delay law supplies a direct two-part path and a component test specific to history observations. No complexity or novelty claim. The proof concerns finite tables and makes no realizability or storage guarantee for intermediate DAG states.

A fresh Sol challenger identified the route via the worse endpoint. Its suggestion that fixed reach fixes eligibility is too strong for hidden targets. The proof uses only visible reach equality plus the delay test. A second Sol audited the path scope, lower bound and prefix semantics. Costs unknown.

edit_control.py groups all 81 two-by-two tables over missing, zero and one by direct lexical answers on five words. Breadth-first search within those finite groups agreed with the Lean planner on 269 connected ordered pairs, including exact length, individual mutations, signatures and endpoints. The 81 cyclic neighboring unequal pairs were rejected. This is bounded evidence on those words, independent of the unbounded proof. A redundant row and target label case passed. The two-row balanced winner moving from (3,3) to (2,4) passed substitution but had no route. A disposable Vepo chain used parents and lexical ranks from its database. Deleting the older dominated base and restoring it both took two steps. A change in the cost to a live ancestor was rejected. Those variants are edits of the extracted table only.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3283 from 635d57f69199e10da8527bfd5d4a0a88d55d36f56e229f555a45122be5ed2727 to b52a0431dbe928bf31dd6672f482f7d69879fbc998a0d6ee114e6f6ef6c5c6a4. Sync and all 506 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 422 modules, 2,187 theorems. Dependencies overlap, propext 2,057, Classical.choice 1,863, Quot.sound 1,946, 128 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-editpaths/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/edit_control.py
    CHECK_CHANGED_FILES="$(vepo ls b52a0431dbe928bf31dd6672f482f7d69879fbc998a0d6ee114e6f6ef6c5c6a4 research/lean)" vepo check

Next bound the least simultaneous change budget and test factorization by column.
