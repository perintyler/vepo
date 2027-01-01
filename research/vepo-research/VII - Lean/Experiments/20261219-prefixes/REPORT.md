# What a request prefix must remember

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Exact key

Fix one history. Take visible request prefixes of length at least two. Extend the history by any common legal graph, then append any identical suffix of visible or fresh inputs to both requests. Compare the Round 2 answers, including the ordered maximal list, the raw winner and the winner on maxima, with absence in both comparisons.

When the targets common to each prefix are visible, the exact continuation key consists of

* the ordered maximal list of the prefix,
* one optional number per target, absent when it is unreachable from some input and otherwise the total of shortest distances minus the smallest total for that prefix.

The columns alone are the exact key for raw winners. Absolute costs can differ. Both keys handle an empty feasible set. The equivalences apply equally to tests allowing only **two new vertices of at most two parents each**. One vertex of arbitrary degree can fail even with unbounded suffix length. This is a result about distinguishability and equivalence classes. It does not minimize the byte size of any encoding.

## Lean statement and proof

In namespace Envelope.Prefix, Relative is equality of common sets and all pairwise cost differences, written as sums of naturals. Raw quantifies over one extension at a time and all suffixes including empty. Full compares MaxKey.answer. PrefixKey.columnLaw, keyLaw and current give the normalization, equivalence and preservation of key equality under further common updates. Key construction uses classical choice. Costs and arbitrary predicate equality are not executable extraction claims.

For necessity assume a finite upper cut B on visible names and row endpoints, with old rows starting only at visible names. UnitRows says visible self entries cost zero and only self entries can cost zero. It does not impose an old graph metric. Require visibility of common targets on both prefixes. The observer uses summed shortest lengths and smaller IDs win ties. Raw recovery requires no ordering assumption on old reach.

RecoverPrefix.repeatWin appends enough copies of a visible common target to force it. This recovers the common set. An empty suffix gives a shared incumbent x. For another common y, PairShift.pair adds a neutral vertex B pointing to x and y and a biased vertex B+1 pointing to B and y. The neutral costs one to each, and at least two to any other surviving target. The biased costs two to x, one to y. PrefixPrice.boundary uses k copies of the biased vertex and n neutral copies with n greater than the incumbent prefix total plus 2k. This excludes all other targets. The incumbent wins precisely below the rival's deficit, including a possible extra lexical unit. RecoverPrefix.sameNeed and recover recover every difference relative to x. The neutral count can be chosen large enough for both prefixes.

For sufficiency, candidates common to a nonempty old prefix are old. Intersecting with the continuation's feasible targets and adding its costs preserve a uniform offset. Relative.sufficient needs no unit rows, common-target visibility or finite bound. For ordered maxima, require transitivity of distinct reach between visible names. Survival.survives and FullPrefix.incremental show that discarded operands cannot suppress an input that survives against the original maxima. Stable first-occurrence filtering yields exactly the same list as reducing the prefix before adding the suffix. This list is independent of score order. To preserve key equality, current needs no minimum arity.

## Sharpness and review

OneFresh and PrefixLimits.sharpTwo use a single edge 0→1 and prefixes [0,0] versus [0,0,0]. With one fresh vertex any new operand reaching 0 must point straight to 0, hence cannot be strictly closer to 1. If 0 becomes infeasible, the common target sets still agree. With the two-vertex probe favoring 1, three biased repeats separate the prefixes. PrefixLimits.hiddenFailure hides 1 in the same graph. Every appended path to 1 passes 0 at less cost, so even arbitrary extensions cannot expose the differing gap.

Sol independently supplied the same pair probe and the one-vertex obstruction. Its proposed ordered-maxima objection ranked common targets by score, a different observation. A separate fresh Sol type audit confirmed key scope and sharpness but misstated Bound.row. Probe.lean requires I x and c<B for H x c n. Thus it bounds c without requiring I c. In particular the hidden example has an upper cut at 2. The explicit common-target visibility hypothesis is substantive. Costs unknown.

[Mohri, Pereira and Riley](https://cs.nyu.edu/~mohri/pub/csl01.pdf) describe potential reweighting and minimization of weighted transducers. Here subtracting a common minimum is the normalization. Necessity comes from reconstructing relative costs with ranked winner queries under legal extensions. The theorem concerns request prefixes within a history. The earlier substitution theorem compares histories on the same requests. No priority claim.

## Independent tests

prefix_control.py checked 5,040 pairs of length-two and length-three prefixes across eight forward DAGs on three vertices. Immediate observations separated 4,259 pairs, the new probe separated another 37 and 744 shared keys. Of the latter, 282 differed in absolute totals. Additional common suffixes preserved those keys. The first run expected a remaining support-only case, but this family had none. A four-vertex fork supplies the missing case with an extra reachable sink. The one-vertex lower example also passed 364 short suffixes for the neutral extension and the three-biased-copy switch.

prefix_fixture.py repeated the two distinct four-input requests from the preceding experiment on a disposable repository. It adds a fresh edit and checks all 157 suffixes through length two over a fixed twelve-ID domain by BFS of actual stored parents. All graph answers and common totals agreed. CLI composition on the two original requests was clean versus conflicting. This is evidence that query payload reuse can fail even when future graph keys agree. No equivalence between abstract extension construction and native content-addressed graph generation is assumed. The BFS computations cached only immutable rows in this private test. No Rust branch tracing or binary refinement.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3219 from 6d16041f92ff56d2754a57dc9ff7d22fcf3794588c9b4c5c5d05c5cb85aeeb70 to 31f21cfffa022a6bffd33f75e7f6d10884e0e9f2b87661f1fe4c83f1c28ca69d. Sync and 320 files verified by path, full revision, bytes and mode. Configured cargo fmt passed with host lock advisory. No Rust tests selected. Usage review found no recurring Vepo failure.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-prefixes/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/prefix_control.py
    python3.13 -B research/lean/prefix_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 31f21cfffa022a6bffd33f75e7f6d10884e0e9f2b87661f1fe4c83f1c28ca69d research/lean)" vepo check

Next characterize the exact residual key for partial visibility, including hidden common targets.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,381 theorems in 261 modules. 98 axiom free, others within propext, Classical.choice and Quot.sound.
