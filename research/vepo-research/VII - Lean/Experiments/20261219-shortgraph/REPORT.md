# Sharp depth boundary for recovery by pure comparisons

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

BinaryQuery.zeroQueries gives a constructive positive result. With a valid scored book, visible reflexive rows whose zero-length routes are diagonal, and minimum distance at most one on every used cell, each used distance is zero for identity and one otherwise. For every nonempty support and every pair of words over that support, free filters the retained entries to exactly the labels minimizing the signed difference and gives their values. The hypothesis need only hold for used cells. In particular unit DAGs of depth at most one satisfy this cost restriction. No further comparison is needed.

BinaryQuery.optimum exhibits a family for every m>0 requiring exactly m additional adaptive pure comparisons in the worst case at depth two. Recover all minimizers of cost at zero among targets used both at zero and its twin, with a valid common book and the whole optimum total predicate free, including absence. BinaryQuery.order, paths and short show that the stated finite unit edges increase both ID and level and give exactly the rows with at most two steps. A hidden hub can serve multiple paths only from a single input. The construction uses the Round 2 scoring convention augmented with the winning score. Deterministic trees receive the tie-broken label and score for visible words of length at least two, with an empty predicate on invalid queries. No graph access, hidden-label input, full tie set or fresh append query. Book construction and total-function access are uncharged.

## Why depth two suffices

The two last sinks A,B cost (1,2) and (2,1) on zero-type versus other inputs. Both are universal. Private i is reachable only from 0, its twin and the corresponding input i. It has profile A unless i is the unique switch, in which case it has profile B. The extra input removes all private options in both global certificates. A mixed word can only select sinks. Whichever switches, it costs word length plus the smaller type count at optimum. Homogeneous words select the input itself. BinaryQuery.scalar covers every query. BinaryQuery.balanced and exchange ensure every eligible private target sees equal counts on every expanded cache seed where it competes. The cache has 2m+5 entries and m+2 survive the two-input filter. BinaryQuery.minima shows the requested set contains A and all unchanged private labels.

Each distinguishing word can charge only one variant. If a nonzero projected input occurs it must name that private index. If all entries project to zero, only the first private label could matter. The earlier baseline-winner test fails here. On [0,i,i] the baseline winner B gives way to private i at the same cost four. BinaryQuery.insulated uses input support instead. The matching scan asks [0,twin,i] for each i, without repeated inputs. The lower bound continues to allow repetitions. It uses the common free information and one necessary query per alternative along the baseline trace.

## Scope and controls

Compare [Bender et al. on DAG common ancestors](https://www3.cs.stonybrook.edu/~bender/pub/JALG05-daglca.pdf) and [Nisan on decision tree sensitivity](https://epubs.siam.org/doi/10.1137/0220062). This is a depth boundary for recovering signed minima from a hidden unit graph by asking pure total-distance winner questions. It does not bound preprocessing or ordinary common-ancestor queries on explicit graphs.

A fresh Sol critic raised the singleton and intermediate-vertex cases. Singletons give no answer, even a doubled singleton picks its diagonal, and hubs are not inputs. A second Sol confirmed the type scope and cache counts. Costs unknown. shortgraph_control.py constructs explicit adjacency and BFS distances, compares common scored seeds and signed reports, tests all 1,450 visible words of length two and three through m=5 and checks both directions of the winner change. A separate disposable native chain supplies a singleton decoder control. Its two visible inputs use only their diagonals and the one-edge shared candidate. Only lexical ranks and parent data are native. Neither synthetic family establishes CLI realizability.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3311 from b0b7798d41227ae76d4d791fb54881500f381b6a8583b9baf9e6a1f73cc11649 to 710c6fba2a5a905cba7445ee2c873cdb0fd6e8b6fb0e6c39619312d9e2f2e6d3. Sync and all 574 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 480 modules, 2,441 theorems. Dependencies overlap, propext 2,307, Classical.choice 2,099, Quot.sound 2,187, 132 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-shortgraph/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/shortgraph_control.py
    CHECK_CHANGED_FILES="$(vepo ls 710c6fba2a5a905cba7445ee2c873cdb0fd6e8b6fb0e6c39619312d9e2f2e6d3 research/lean)" vepo check

Next allow arbitrary fresh extensions for each scored comparison.
