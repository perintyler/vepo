# A lexical cutoff for unbounded history paths

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Capping.clipSame starts from a baseline T and any substitutable table U on the same finite rectangle. Accept compares each ceiling paired with its target j against every baseline winner-used shortest cost at the same source, paired with its actual winning target d. If (ceiling,j) is at least (cost,d) in lexical order in each such comparison, all finite U entries can be clipped simultaneously to the smaller of their value and their ceiling. Missing entries stay missing. The resulting table remains substitutable. This is a sufficient condition. A ceiling at the maximum winning cost is allowed if j loses or matches the relevant ties.

More generally Capping.safe deals with pure exact answers on abstract rows. H and G agree on all visible words with at least two letters and A is a speedup of G. Every A entry at a visible source must be reachable in G and either no cheaper than G's shortest cost or lexically at least every pair used there by a baseline winner. This suffices without finite support or a finite ID bound. The finite-table result also maintains visible reach, hence by Duel.history gives Round 2 substitution under legal separated extensions. The rank used is the fixed common order of labels.

For each candidate word w, separate the occurrences where the baseline guard is needed. Let u contain the remaining occurrences. Focus on the word w followed by k copies of u, taking k one larger than the entire original cost of w at this candidate in G. The support is unchanged. A baseline winner on this word must cost at most the candidate on u alone, since an integer disadvantage of one repeated k times is already too expensive. Every other occurrence can be charged against this same winner by the guard, respecting the lexical tie. If the candidate became no cheaper in total, no repetition is needed. This finite argument avoids a continuity or compactness assumption. Sol independently found a limiting argument on the same support.

## Paths and limit

Uniform clipping at B+1 is safe if all present baseline costs on the grid are at most B. Narrow shows clipping cannot increase Hamming distance. Capping.cutoff proves both directions for every k, including zero. Between two B-bounded endpoints a k-path exists iff it exists with all intermediate in-box costs at most B+1. Inside allows zero-width agreement edges, useful for restoring endpoints outside the grid. No path length bound, additional restriction on editable columns or native realization is asserted.

Original, extraSame and steals give a sharp uniform clipping failure. For every B one input has target one at cost B. In the equivalent table add hidden target zero at B+1. Clipping it to B steals the first tie on the doubled input. This refutes universal clipping at B. The second endpoint exceeds B, so it leaves open a tighter bound for paths between two B-bounded endpoints. The independent Sol type reviewer confirmed this distinction, the Accept quantifiers and the role of agreement edges. Costs unknown.

Compare [Colcombet and Daviaud on approximate comparison of distance automata](https://openaccess.city.ac.uk/id/eprint/21296/1/version_journal_v3.pdf). The shared setting is minimum additive cost over words. Here a whole word uses a single target, absence matters, and a lexical winner is observed together with the cost. The finite focus argument gives an exact clipping guarantee for this restricted setting. No novelty or general automata result is claimed.

## Controls

cap_control.py compares the checked history decision against direct arithmetic on all 16 single-input profiles over missing and 0 through 2 at two targets, for all nine ceiling pairs in 0 through 2. All 81 satisfying the guard work. Of the rest 14 preserve answers and 49 change them. The rank counterexample succeeded at B=0 through 5. For the balanced two-row tie, uniform caps 0 through 4 fail and 5 and 6 pass. In the separate chain translation, the dominated older base is raised synthetically to 99999. Caps 2 and 3 pass and zero fails. Only parents and lexical ranks come from the native disposable fixture.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3290 from 26642355b7912b7517bd32520b4c71e966644fd20944285a61ed604c6298a798 to 50ca0aca14f9705ed652cfab49e77550f7b8423af05e5fb982340c3bd98cc03b. Sync and all 517 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 431 modules, 2,225 theorems. Dependencies overlap, propext 2,095, Classical.choice 1,901, Quot.sound 1,984, 128 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-capping/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cap_control.py
    CHECK_CHANGED_FILES="$(vepo ls 50ca0aca14f9705ed652cfab49e77550f7b8423af05e5fb982340c3bd98cc03b research/lean)" vepo check

Next compute the exact least simultaneous edit budget via finite column graphs.
