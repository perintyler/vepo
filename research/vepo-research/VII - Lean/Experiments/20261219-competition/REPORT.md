# Recovering cost differences from old winner IDs

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Decision rule

In one fixed history take two visible prefixes of length at least two. Ask whether every common suffix of visible old inputs will produce the same raw winner ID, including absence. Use the Round 2 sum over all operands with repetitions and least-ID tie break. For each prefix build this graph.

* Vertices are the IDs that win after at least one visible suffix, possibly empty.
* Join two IDs if each can win while the other remains feasible. The two witnessing suffixes can differ.

For each vertex retain its connected component's least ID and its signed prefix cost minus the prefix cost of that representative. All other IDs map to none. **Two keys agree exactly when every old suffix agrees.** Equivalently compare live sets and compare the prefix cost differences on each edge appearing in either graph. No finiteness, old diagonal, target visibility, metric, transitivity or reach reflexivity assumption enters the raw old-only result. The component key is a mathematical function. For infinitely many live IDs it need not be a finite record.

For a bounded old row, this is also exact for raw IDs after arbitrary nonbranching extensions. Add the ordered maximal list for full graph answers, assuming transitivity of distinct visible reach. To upgrade agreement to arbitrary branching, only the gaps between component representatives still need checking. In particular branching adds no distinguishing power after old agreement if the graph is connected or the two prefixes together contain every visible label.

## Lean definitions and argument

Envelope.Competition uses Envelope.Row, Picks, Copies.cost and Common, plus Residual.Live, OldOnly, Match and EqualAt from the preceding result. BlockExchange.exchange permutes operands and repeatedly substitutes one visible prefix for the other. Old-only agreement thus preserves the winner when m copies of u are exchanged for m copies of v, with any common visible remainder.

BlockPrice.grow proves the crucial discrete step. With m copies on each side, add a block z on which the current winner i remains feasible. Suppose z costs i less than m. Each optimum increases by an integer between zero and that cost. Before and after the step the difference of the two optima is a multiple of m, as the winners agree at each endpoint. The difference cannot change. Thus the prefix cost shifts at the old and new winners agree. The new winner pays at most what i paid on z, so induction allows arbitrarily many further copies.

MutualWinners.move starts from m copies of a winning word u+w, choosing m one more than the winner's cost on z. After adding m copies of z, the winner is the one for u+w+z by permutation and replication. For a competing pair use the witnesses w,z in both orders. The resulting winner at u+w+z joins the two shifts. required establishes necessity. No global bound on cost or target count is used.

For sufficiency CompetitionLaw.middle compares winners on u+w and v+w. Live-set equality makes both feasible on u+v+w. Its winner competes with the first in the graph for u and the second in the graph for v. Hence the relative preference of the first two cannot change. sendWinner and exactLaw cover both directions including failure. FaceSupport.restrict computes each directed condition by liveness with a restricted visible alphabet. Adding prefix support can only delete edges. oneSide tests only the graph of the smaller support under containment, and shared reduces equal-support comparisons to just that graph's gaps.

ComponentKey.uniform carries gap equality along paths. canonical, ComponentLaw.keyLaw and stable establish the component representation and its preservation by further old inputs. noForkKey uses Bound and Strict for full answers as above. ForkValue.upgrade needs only old agreement and checks exactly the representative gaps for Match. Prior rawLaw equates Match with arbitrary legal separated extension equivalence under Bound. Prior sound gives sufficiency without the bound. allSeen exploits joint visible coverage to make every live ID reachable from every visible source.

## Negative result and independent review

ComponentTie and ComponentBoundary formalize a three-input table. Inputs 0, 1 and 2 cost their own number to target 0. Target 1 costs zero from 0 and 1 and is absent from 2. Compare [1,1] with [0,0]. Both live sets are {0,1}. The first selects 1 until 2 occurs. Its graph has no edge between distinct IDs. The second initially selects 0 by rank, and can select 1 after input 1. Both give all-zero gaps to their own representatives. Tie.insufficient refutes dropping the representative field and refutes using just the first graph in general. It does not rule out encodings that compress the partition.

A fresh Sol independently derived the middle-winner argument and suggested rational interpolation with componentwise-minimal endpoint costs. The checked proof uses only natural blocks and elementary integer inequalities. Another fresh Sol confirmed scope and the singleton-encoding caveat after three read-only commands. Inference costs unknown. Draft issues included an unavailable tactic and a deprecated conditional lemma, corrected in the final replay.

[Heydenreich, Müller, Uetz and Vohra, Theorem 1](https://ris.utwente.nl/ws/portalfiles/portal/6524526/ecta7168-3.pdf) characterize uniqueness up to translation by antisymmetry of distances in allocation graphs. The comparison here concerns actual sums realizable by prefix repetition with partial feasibility and deterministic ties. Mutual competition suffices for an edge equality by block substitution. Different prefix graphs are reconciled by one concatenated request. This is a related identifiability question, with no priority claim.

## Checks on finite inputs and on Vepo

competition_control.py compared 10,935 prefix pairs across all three-input, two-target tables with entries missing, zero or one. A single exclusion or at most three repetitions of one favorable input suffice to reach an attainable winner in this family. The enumerator checked those cases, including the empty suffix. It found 5,253 agreements surviving arbitrary forks, 96 old agreements requiring distinct branching keys, 5,538 disagreements distinguished by the map without labels and 48 more requiring labels. A separate three-target control has a connected graph missing its endpoint edge.

competition_fixture.py builds a disposable repository. The first attempted ancestor shortcut returned the descendant unchanged. The retained negative control asserts this. Using two sibling branches created a fork with costs three to x and two to its parent. The [x,x] and [x,x,x,x] requests agreed under 121 tested suffixes of visible inputs and a unary child. Appending three copies of the fork selected the parent at total eight versus x at total nine in BFS of stored parents. Maxima in both cases contained the single fork. The draft expectation that both CLI commands would collapse to that fork was false. Three independent reruns and the saved test saw clean marker 1 versus a conflict with marker 0. These are implementation observations. They do not establish that raw winner choice caused the conflict, or that arbitrary mathematical probes are realizable by the CLI.

## Reproduction

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3225 from 85f15914ee3e60ac9b620cbb06e897039d9c5e308d34f12dad76178a08be4f74 to 1597cb1f35dd38454fca77bc889cccec169debdde87683cafb2163fcbcb5fcc0. Sync and 344 files verified by full ID, path, mode and bytes. Usage review found no recurring Vepo failure. Configured cargo fmt passed with host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-competition/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/competition_control.py
    python3.13 -B research/lean/competition_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 1597cb1f35dd38454fca77bc889cccec169debdde87683cafb2163fcbcb5fcc0 research/lean)" vepo check

Next build a finite decision procedure for attaining a specified winner under partial visibility, preserving lexical ties and missing columns without a guessed repetition cutoff.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,474 theorems in 281 modules. 101 axiom free, others within propext, Classical.choice and Quot.sound.
