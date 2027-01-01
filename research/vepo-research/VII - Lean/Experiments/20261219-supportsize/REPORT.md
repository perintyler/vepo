# Opposing targets bound the support of a distinguishing word

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Result

For the directional question of whether every feasible H bid is matched or beaten in G, r listed targets of G suffice as a bound on the number of distinct source IDs tested, with a floor of one. There is no dependence on the number of targets of H. In the other direction exchange H and G. This is tight for every r, including zero. Word length includes repetitions and can still be very large.

Envelope.Width.side is an equivalence for Valid and Listed data. Few means the word is contained in some list of at most the stated size. A duplicate target can inflate r. UpTo tests Improves by the original lexical (score, ID) order, at every length at least two. Width.history adds common Bound and visible reach equality to the two directions for exact Round 2 substitution over separated extensions. No reach transitivity or path-cost bound is needed for this support result.

With K≥2 bounding both tables' reported costs on visible inputs, d visible list positions and target list lengths L and R, WidthDiameter.lean gives the sufficient SameTo arity bound

    s = min(d,max(1,L,R))
    max(2,s floor(sqrt((s K²)^s))).

At d=8, K=3, L=R=2, this changes 214,990,848 to 36. The arity bound is not asserted optimal. One-sided short uses just the opposing count. This is a replacement result. It can change multiplicities and need not select a subword.

## Proof and critique

MoveFace through SupportCount sharpen the earlier sparsity theorem for natural counts. Keep a nonempty total plus one ordinary test per clause by choosing a true disjunct. If columns outnumber tests and there are at least two columns, reach a boundary point with one zero count. At a vertex without a zero, independent tight rows must exhaust the tests and the total. Orient a cofactor direction increasing a test while preserving the total and the others. Its sum is zero and it is nonzero, so some count decreases. Pivot to the first zero and recurse. Doubling restores length two.

WidthCount drops same-side comparisons. WidthHistory.escapes uses one feasible odd tag strictly beating every available opposite even tag. It need not win within its own side. The directional theorem turns that into failure of the Round 2 winner envelope. WidthDiameter applies the earlier short-solution argument to this restricted system. The method is related to [conic Carathéodory, Fact I.2.7](https://www2.isye.gatech.edu/~nemirovs/CUPProjectIniNoSol.pdf#page=96) and the [determinant generator argument of von zur Gathen and Sieveking](https://ii.uni.wroc.pl/~aje/WordEq2015/papers/VonZurGathen.pdf). Nonemptiness when the scores all vanish needs additional reasoning. Sol independently gave a rank argument and the cyclic all-tie example. A fresh Sol reviewed the seven main modules and checked WidthZero separately. Inference costs unknown.

WidthSharp gives r sources, r opposing targets and a new last-ranked fallback. Each old target is missing from just its own source. Every present distance is one. Proper supports leave an earlier common target. With all sources the old side has no common target and the new fallback wins. Reverse improvement holds everywhere and visible reach is identical. WidthZero handles no opposing targets by repeating a single visible input. The formal lower examples are optional-cost tables without self entries. They establish sharpness in this model.

## Empirical controls

width_control.py tests 126 support masks in sizes one through six, including duplicated source lists and separate cyclic inequalities enforcing all counts equal. The singleton cyclic test initially used a positive coefficient in place of a cancelling self-difference. Corrected before save. The native projection matches all eight masks at three, with a separate change when a cheaper fallback is substituted, and empty sides are explicit controls.

width_fixture.py builds two disposable three-input Vepo histories using a shared set of four sinks in lexical order. Read-only parent BFS verifies the profiles. Each graph also has self entries and a common older base absent from the projection. With inputs aligned by position, all 168 ordered words of lengths two through five on proper supports agree, and all 192 on full support switch both raw and reduced winners from the older base to the new fallback. Both CLI compositions read marker 1. The native fixture illustrates a support threshold, with extra targets beyond the finite lower example. No inference about Rust implementation correctness or actual store replacement.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3272 from bd0c93416d0c0a14bc93be2c9ec6b463195f1266d8c09c1f3336bb94129b9074 to 60be875a976bbb1bc3e6aff3438129d530b6aff99d0093c0197d1615d075085d. Sync and all 484 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 403 modules, 2,080 theorems. Dependencies overlap, propext 1,958, Classical.choice 1,769, Quot.sound 1,851, 120 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-supportsize/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/width_control.py
    CHECK_CHANGED_FILES="$(vepo ls 60be875a976bbb1bc3e6aff3438129d530b6aff99d0093c0197d1615d075085d research/lean)" vepo check

Next determine exactly which cells inside winning target columns can be delayed or suppressed and how to test them.
