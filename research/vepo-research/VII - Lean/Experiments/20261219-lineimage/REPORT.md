# Exact normalized table image and optimal length eight

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

For the four fixed Round 16 record words AGB, AGDMM, CMMGB and CMMGDMM, write the LCS scores of any target as s,s+g,s+h,s+g+h+d. CutModel.Alignment.characterize proves attainability exactly when

    −1 ≤ g,h,g+d,h+d ≤ 3
    −3 ≤ d ≤ 1
    |g−h| ≤ 3.

The first line charges the replaced block. The second uses the arbitrary-gap rectangle bound. The third follows from the common MM subsequence in the two mixed sources. It excludes exactly two otherwise legal triples. The catalogue directly verifies 68 targets in Lean, one per remaining triple. Omega proves coverage, count proves membership-list size and distinctness. The list is also executable. No reliance on trusting the search that supplied the targets.

Complete and priceCount give precisely 68 relative distance vectors, subtracting the old price from the other three. Encode maps each triple injectively to (2−2g,2−2h,4−2(g+h+d)). PriceThreshold proves that a replacement of length at most n exists for every target iff n≥8. A replacement need not be a subsequence, and the absolute price at 00 may change. This formalizes the normalized part of linetarget. The 180 exact score profiles and length ten remain finite computational findings.

The obstruction is AGBMGDMM with code (2,−1,1) and relative prices (−2,4,0). Scarce bounds the both-new score by twice the left-only score plus one, forcing s=3. If length is at most seven, every record except A and B must be used in the five both-new matches. Their first record must be C or M, occurring before a matched G,B. That gives three left-only matches when only two were allowed. Sol independently identified the two exclusions and a length argument. A fresh Sol reviewed the catalogue, quantifiers and row evaluator.

## Controls

image_control.py agrees with the independent row search and direct subsequence replay on every vector. See [Allison and Dix](https://par.cse.nsysu.edu.tw/resource/paper/2013/131204/1-s2.0-0020019086900918-main.pdf) for the bit recurrence cross-check used in linetarget. Changing DMM to DNN removes the shared marker assumption. The first two tested targets DNNB and ACMM still give legal vectors. ADNN and CMMB then give the missing vectors (−4,4,0) and (4,−4,0). The classification uses six specific symbols, two repeated markers, a single separator and no other common context. No compiler or timing claim. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3433 from c3370eacb423e9687de701d7107efaed5a708c2e84941afa05b4412f47d7cbb6 to d48fa184c416a3a55ac2bf94200e8a43b39bb0ee8444737972f7e6cdf665db5d. Sync and all 941 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 803 modules, 3,609 theorems. Dependencies overlap, propext 3,407, Classical.choice 3,125, Quot.sound 3,250, 198 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-lineimage/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/image_control.py
    CHECK_CHANGED_FILES="$(vepo ls d48fa184c416a3a55ac2bf94200e8a43b39bb0ee8444737972f7e6cdf665db5d research/lean)" vepo check

Next compute minimum copies for one pair.
