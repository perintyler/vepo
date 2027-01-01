# When a fresh append tests all alternatives at once

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Pool.oneOptimal and Pool.optimum give different exact worst-case budgets on two families that both need m adaptive pure comparisons for each m positive. Give a planner the common complete book and the entire optimum-score predicate for every extension query. Recover the set of labels minimizing cost at zero among those used both at zero and at its twin. In BinaryQuery the budget falls from m to one. In QueryDAG it stays m. The two families have different cost perturbations. This comparison does not identify depth as the reason for the difference.

A request in Pool.Valid specifies its own finite acyclic extension, with parents visible or fresh at lower topological ranks, and one word of length at least two over visible or new labels. Old IDs occupy the block below 4*N, including unused positions. Pool.ask gives one least lexical minimum-sum ID and its score. Illegal or infeasible questions have empty replies and cost one if asked. Extensions are independent. No hidden vertices as inputs, graph access or all-tie lists. This isolates a scored single comparison in the Round 2 extension semantics. The released observer includes both full and maximal ID comparisons and omits scores. Those are separate issues. Results concern deterministic adaptive trees with arbitrary classical branching and output membership. No bound on work, number of appended edges or book preparation.

## Reusable lemma

Pool.liftBest uses the first-entry factorization in Envelope.splitSum. A winning old label stays a pure winner for the chosen entries. Given any relation that can match each pure winner to a winner at equal cost, each extended winner has a matching feasible label at the same cost, including fresh diagonals. Applying both directions proves equal optimal costs. Pool.liftLoss additionally proves the following. Suppose every pure answer moves only to a later or equal lexical rank and only when a designated label formerly won. The same property holds for every extension, including fresh competing labels. Pool.graphLoss and graphBack discharge this for the depth-three family using the scalar midpoint bound. Each alternative must then be charged to a different query on the baseline transcript. A fixed m-word scan still suffices via empty extensions. Pool.graphFree and binaryFree include arbitrary extension scores, even absence.

## Falsifier for extrapolation from pure words

In the depth-two family append a single child of the m private nonzero inputs and compare [0,child,child]. Every unchanged private sink and A costs seven. B costs six. A switched sink costs six and beats B lexically. Neither a fresh vertex nor a private hub can win because the zero input has no such common target with the child. The observed label identifies the alternative or baseline. The unchanged minimum makes the free score information alone insufficient. Pool.pooled proves the exact winner, works the recovery and nontrivial the lower bound.

Compare [Dorfman's pooled tests](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf). A binary pooled result normally requires further identification. Here the lexical tie itself communicates the index. The new issue is when such a pooled test can be realized by a common legal graph extension and when it is impossible. A fresh Sol independently derived the child query and a midpoint proof by comparing individual route costs. Another Sol checked the type-level interpretation and emphasized the fresh-ID cut, independent requests and free scores. Costs unknown.

pool_control.py evaluates the Lean trial and predicted winners against independently generated distance rows and shortest paths through a fresh child. Every subset of private parents through m=5, both families, six words per subset. All 744 questions and 3,840 comparisons passed including empty parent set, shared diagonal and mixed inputs. A disposable native chain provides parent data and ranks for a separate synthetic child and disjoint control. These tests do not establish native realizability of the families or graph appends.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3315 from 710c6fba2a5a905cba7445ee2c873cdb0fd6e8b6fb0e6c39619312d9e2f2e6d3 to b6e69a121540c6a1bd4272dcfb61dcab4b1d2eb0f5382fd2a5d1b7ecbe5b5e41. Sync and all 584 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 489 modules, 2,473 theorems. Dependencies overlap, propext 2,338, Classical.choice 2,127, Quot.sound 2,218, 133 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-pooling/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/pool_control.py
    CHECK_CHANGED_FILES="$(vepo ls b6e69a121540c6a1bd4272dcfb61dcab4b1d2eb0f5382fd2a5d1b7ecbe5b5e41 research/lean)" vepo check

Next observe both full and maximal winners in one request.
