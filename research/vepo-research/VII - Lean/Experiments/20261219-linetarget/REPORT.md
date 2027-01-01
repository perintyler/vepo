# Short target representatives for LF alignment

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

For Round 16's two-site words take old records A,B, replacement records CMM,DMM and a common gap G. Symbols are distinct except for repeated M. CutModel.Alignment.score on lists of Option Nat computes LCS length. Bound and achieve give optimality and attainment. CostLaw gives the least Pins.Lines.Cost for source v and target u as their combined lengths less twice the LCS. This formalizes the retained-subsequence objective. An operational edit-script equivalence and implementation correspondence are separate questions.

For arbitrary finite source lists reduce keeps a subsequence of the target using only source letters. Length is at most the sum of optimal LCS lengths, hence at most the sum of source lengths. Unite takes a union of the selected target positions. This preserves each optimum and decreases all prices by the number of dropped records. Twenty specializes the length bound to 20 for the four words. Lower shows that ACMMGDMMB has a score profile requiring at least nine letters, since all three old-source symbols and the seven both-new symbols must be accommodated, with one shared G. This refutes the longest-source bound for score profiles. A Sol critic supplied the nine-letter idea. A separate joint type review confirmed the lower bound is for exact scores. It does not imply a nine-letter lower bound for costs modulo a constant.

## Finite evidence

alignment_control.py explores the simultaneous LCS rows breadth first. Alphabet ABCDGM plus one unmatched symbol suffices because any other input misses every comparison. Each state gets a shortest word. Replaying every edge with the bit recurrence of [Allison and Dix](https://par.cse.nsysu.edu.tw/resource/paper/2013/131204/1-s2.0-0020019086900918-main.pdf) and scoring every shortest word independently by direct source-subsequence enumeration gave agreement. Nine witnesses were also evaluated by Lean. The search found 2,736 reachable states, 19,152 transitions, 180 score profiles and 68 cost tables modulo the first cell. Longest shortest lengths were 12, 10 and 8 respectively. ACGBMMGDMM needs ten for its scores, AGBMGDMM eight for its relative costs. Shortest words need not be subsequences of a given input target. No formal certificate for these enumeration counts or minimal distances. The finite computation compares four simultaneous rows, retaining witnesses, with no runtime claim.

Mixed price values were −2, 0, 2, 4 and 6. The critic's proposed (3,5,5,4) score example has contrast −3, correcting their arithmetic of −4. AGDMMCMMGB verifies this profile and gives price +6. Costs unknown. No native Vepo claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3430 from b3274b05313e873e87a05bd6693ee2de43a93ac483e6396a419ee17ae0874f67 to c3370eacb423e9687de701d7107efaed5a708c2e84941afa05b4412f47d7cbb6. Sync and all 927 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 791 modules, 3,547 theorems. Dependencies overlap, propext 3,347, Classical.choice 3,069, Quot.sound 3,194, 196 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-linetarget/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/alignment_control.py
    CHECK_CHANGED_FILES="$(vepo ls c3370eacb423e9687de701d7107efaed5a708c2e84941afa05b4412f47d7cbb6 research/lean)" vepo check

Next prove the interaction range analytically.
