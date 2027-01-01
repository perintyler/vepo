# Literal file degree and scaling unequal widths

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 1 verified 20 December 2026. Possibility SHA-256 a6eec7c889c22574a5e2ef28dc5648ec2924b5790cae9b446c67637bf0295a13, manifest 8fe8c959bff60849e7d81a5e87cf5d982161a94e87eff41a27ce6dac81d98a4a.

Round 2 Foundations F05, Transfer from the literal construction, and Round 1 Possibility, ordered residual lower bound. [Nisan and Szegedy, §1.1](https://web.vu.lt/mif/s.jukna/boolean/Nisan-Szegedy.pdf) recall Boolean polynomial representation. We use rational coefficients, alternating restrictions and optional block rendering. Only the bounded literal oracle is modeled. See literalgrid for the separate disposable native grep correspondence check. No timings. Costs unknown.

## Machine checked

Multilinear.product concatenates independent bit groups, with alternating bits within each group. ProductTop yields the product of the signed weights and productDegree gives twice the sum of widths. For the actual equal-width file, endpoints splits the bit word. ReadsBits proves the bounded lengths re-encode to the same choices. Law applies the literalgrid physical theorem, including the orientation of the probe at each end of an assigned segment. LiteralTop and literalDegree establish the released coefficient (2^(b−1))^(2k) and exact degree 4kb. The case b=0 uses natural subtraction and gives the constant one.

Scaled takes independent groups of width b≤m and scales both zero lengths by 2^(m−b) for a common forbidden length 2^m. There is one fixed separator between groups and also a trailing separator. ScaledTop and scaledDegree apply to this normalized layout. They do not model an independently specified heterogeneous edit implementation. TooShort proves that one unscaled shorter pair cannot hit the larger threshold. Broken gives zero top coefficient when the threshold exponent is one larger than a positive width.

## Checks and limits

The first challenge exposed ambiguity about separator placement. A one between the assigned and probe blocks at the same endpoint destroys the comparator. The physical construction places it only between adjacent endpoint sums. The reviewer also suggested scaling. Its alternating-sign magnitude prediction fails at width two, as verified in topdegree. A fresh auditor checked the uniform physical and scaled layouts. A follow-up audit confirmed the precise single-block scope of the unscaled negative theorem.

bit_degree_control.py verified 75,239 masks across individual and combined tests, including the 65,536-mask literal case with coefficient 16. It evaluated the direct scaled strings, the unscaled controls and eight Lean coefficients. For widths 1,2,3 the scaled coefficient is 8 and the unscaled coefficient vanishes. These integer calculations are separate from the kernel proof.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3496 from dcabfe0c1f1bb752ce9e2cc38ed3087af6f9791e1951b6aa92cc4660ca25b194 to e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36. Sync and all 1095 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 940 modules, 4,121 theorems. Dependencies overlap, propext 3900, Classical.choice 3539, Quot.sound 3705, axiom-free 217.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-griddegree/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/bit_degree_control.py
    CHECK_CHANGED_FILES="$(vepo ls e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36 research/lean)" vepo check

Next derive the sharp rank bound for degree-limited functions.
