# Exact interaction range of two separated changes

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

Write S(a,b) for LCS of a fixed target with a ++ w ++ b, where w is any fixed middle word. CutModel.Alignment.rectangle gives

    S(a,b)+S(p,q)−S(a,q)−S(p,b) ≤ max(min(|b|,|p|),min(|q|,|a|)).

There are no assumptions on distinctness, marker layout, gap length or relative block lengths. SplitCost splits an optimal subsequence at a source boundary. Monge proves the increasing marginal score of adding a prefix to one string as the other gains a suffix. This is the semi-local LCS inequality, cf. [Tiskin, section 4](https://link.springer.com/article/10.1007/s00453-013-9830-z). Ordered compares the two positions where the first blocks finish. In one order the loss is bounded by both |b| and |p|. Reversing order exchanges the roles. This gives a direct length bound for a changed pair of files. The first, more specialized proof of a single-gap cut is retained in singlegap.log.

Price delta is the two diagonal insertion/deletion prices less the crossed prices. Equation cancels source and target lengths and multiplies the score contrast by −2. Range gives both price bounds and evenness. Triple limits old blocks of length at most one and new blocks of length at most three to −2, 0, 2, 4 or 6. Image proves every one occurs for the Round 16 shape A/CMM, G, B/DMM on six named symbols. Witness targets are BC, empty, M, MM and DCMM. This is a formal replacement for the finite interaction search in linetarget. It says nothing about the number of normalized price tables.

## Controls and caveats

extreme_control.py enumerates direct subsequences on 8,505 short binary instances, then compares Lean with Python for ten examples including collisions. Increasing both long lengths to four allows +8. With b and p both AA, a and q both B and empty gap, target AA gives −4. My preliminary control placed AA in a and b, yielding +4. Both computations agreed, so I corrected the negative witness before the guarded save. Sol challenged the original problem and separately the arbitrary-gap version. The joint type audit confirmed exact attainability only for standard. A reviewer's further assertion that the same bound survives arbitrary surrounding context fails. With empty a,b,w, single-letter p=X and q=Y, target XY and common trailing X, the four scores in diagonal-first order are 1,2,1,1. Contrast 1 exceeds a bound of zero. The next experiment treats common context separately. Costs unknown. No native Vepo claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3430 from b3274b05313e873e87a05bd6693ee2de43a93ac483e6396a419ee17ae0874f67 to c3370eacb423e9687de701d7107efaed5a708c2e84941afa05b4412f47d7cbb6. Sync and all 927 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 791 modules, 3,547 theorems. Dependencies overlap, propext 3,347, Classical.choice 3,069, Quot.sound 3,194, 196 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-lineextrema/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/extreme_control.py
    CHECK_CHANGED_FILES="$(vepo ls c3370eacb423e9687de701d7107efaed5a708c2e84941afa05b4412f47d7cbb6 research/lean)" vepo check

Next correct the limit for common outer context.
