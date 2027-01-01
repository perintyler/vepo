# Extremal partial costs of live targets

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Pure compares the best lexical ID and attained sum or absence on every visible word of length at least two. In Round 2 the ID-only history observer reveals those sums by legal probes under the old label bound. The following abstract results require only Pure. They do not rely on a finite number of labels or a graph implementation.

Split a visible prefix into words u and r. A target is live if it can win on the prefix followed by a visible continuation. Price that target on u alone with repeated occurrences charged repeatedly. Prices.live and extremes prove invariance of the live labels, the minimum and maximum when attained, and every label attaining either one at its exact value. This includes ties and the cases of empty u or r. Prices.bounded compares every upper bound, so unboundedness is invariant too. With no live labels every upper bound holds and no label attains an extreme.

Take a word w = u ++ v witnessing a live target, v including the initial remainder and continuation. Compare the words w ++ u and w ++ v. Each has the same eligible labels as w. If the cost on u changes between equivalent rows, neither added word can retain the old winner, since agreement on the two totals would determine that cost by subtraction. Switching winners gives a strictly lower cost on the part added. For v this forces a strictly higher cost on u because the old winner was optimal on w. Prices.sandwich also compares across the two histories. Each live cost on one side is bounded by live costs on the other side, with equality permitted only at the same label. This is why a tie at either extreme is preserved in full.

## Sharp one-input test

Prices.siteLive identifies singleton-prefix liveness with Cells.Used. If a used distance changes, siteMove exhibits two other targets bracketing it strictly in both rows. Prices.span forces two used costs at that input in the original row to differ by at least three. Symmetry applies. Equivalently a span at most two pins all used costs at that input.

Prices.tightSame and sharp exhibit the exact boundary. Two visible input labels 3 and 4 see hidden profiles (1,4), (4,1), and a first-ranked target moving from (2,3) to (3,2). Every word keeps the same answer. The first-ranked target wins balanced words and its price at 3 changes even though all used costs there lie between one and four. This is a change at two entries. A span of three alone cannot guarantee a particular edit is safe.

Compare [Bernhard and Rapaport on Danskin's theorem](https://www-sop.inria.fr/members/Pierre.Bernhard/publications/berrap95.pdf), where directional differentiation selects extrema among active optimizers. Here two finite append operations expose strict bounds across histories, including lexical identities on ties, without differentiating a continuous extension. A fresh Sol challenger independently derived a large-repetition proof on each tie. A second Sol confirmed the extrema, unbounded and empty cases and the precise scope of sharpness. Costs unknown.

## Checks

price_control.py compares the certified marked entries with direct scoring and checks 1,225 combinations of positive two-input counts through seven and partial counts through those totals. Both tables give the same extreme pairs on every partial word. The one-entry patch fails substitution. In a disposable Vepo chain the two later IDs retain their marked entries after omitting the hidden older base. Changing the live ancestor cost moves the observed maximum. Only the stored parents and lexical ranks come from Vepo. These controls modify extracted rows.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3294 from 89ea2ed6743c5c978f5c7784a08e538587c2a430413d599e86c2939f9b313d73 to db526dfa4cc114922f6a81044d1e491d3461126b15f23c50f4f3861f8cbc2ec7. Sync and all 529 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 441 modules, 2,262 theorems. Dependencies overlap, propext 2,131, Classical.choice 1,933, Quot.sound 2,019, 129 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-liveprices/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/price_control.py
    CHECK_CHANGED_FILES="$(vepo ls db526dfa4cc114922f6a81044d1e491d3461126b15f23c50f4f3861f8cbc2ec7 research/lean)" vepo check

Next test signed directions among targets used at all supported inputs.
