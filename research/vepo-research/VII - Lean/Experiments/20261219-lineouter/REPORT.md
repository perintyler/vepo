# What surrounding text can change

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

For the separated changes in Round 16, allow a fixed common prefix L, gap W and suffix R. Sources have the form L X W Y R with X=A or P and Y=B or Q. Lower case denotes each length. The target is common to all four prices. Let

    E(l,a,p,b,q,r) = min(a+p, b+q, max(min(b+r,p+l),min(q+r,a+l))).

CutModel.Alignment.priceInterval states an iff at every tuple of seven natural lengths. Across all choices of contents and target, diagonal minus crossed insertion/deletion prices take exactly the even integers between −2E(l,a,p,b,q,r) and +2E(l,a,p,q,b,r). The gap length drops out. For fixed contents only containment follows. For one versus three at both sites, the standard shape without outer context realizes −2 through +6 in steps of two. With a suffix of length two and no prefix the length-only interval is −6 through +6. With prefix and suffix of length three it is −8 through +8.

The rectangle inequality absorbs the common prefix into both left arms and the suffix into both right arms. Removing matched letters by block gives the two other bounds. Compare the semi-local LCS method in [Tiskin](https://link.springer.com/article/10.1007/s00453-013-9830-z). The additional step here is exact attainability for each length tuple. For an allowed nonnegative LCS contrast k in the first branch, set u=max(0,k−p) and v=max(0,k−b). Take target X^(2k)Y^(2k) and the seven blocks Y^u, X^u, Y^(k−u), empty, X^(k−v), Y^v, X^v with a third padding symbol. Block and zig force scores k+u,k+v,u+v,k in diagonal-first order. PadAdvantage proves deletion of padding leaves the contrast unchanged. Swap the arms for the other cases.

## Controls

An earlier Sol conjecture that common outer context cannot matter is false. Target XY and suffix X give price −2 for empty A,B,W with P=X,Q=Y, exceeding the original LCS limit zero. A fresh Sol independently found the corrected construction. Another verified the quantified scope. Costs unknown. outer_control.py tested 3,206 constructions in both directions with direct subsequences and 19 Lean examples, independently varying both outer lengths. The first driver is in first.log. I interrupted it during evaluation of the recursive score. The replacement table evaluator computes whole suffix rows. FastLaw and rapidLaw prove equality on every input, and the revised driver completed all examples. Separate Sol review covered these two laws. No proof of runtime, no native implementation tests and no guarantee at fixed record contents.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3433 from c3370eacb423e9687de701d7107efaed5a708c2e84941afa05b4412f47d7cbb6 to d48fa184c416a3a55ac2bf94200e8a43b39bb0ee8444737972f7e6cdf665db5d. Sync and all 941 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 803 modules, 3,609 theorems. Dependencies overlap, propext 3,407, Classical.choice 3,125, Quot.sound 3,250, 198 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-lineouter/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/outer_control.py
    CHECK_CHANGED_FILES="$(vepo ls d48fa184c416a3a55ac2bf94200e8a43b39bb0ee8444737972f7e6cdf665db5d research/lean)" vepo check

Next determine all attainable normalized tables for the standard shape.
