# The full interaction term of one binary boundary

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 1 verified 20 December 2026. Possibility SHA-256 a6eec7c889c22574a5e2ef28dc5648ec2924b5790cae9b446c67637bf0295a13, manifest 8fe8c959bff60849e7d81a5e87cf5d982161a94e87eff41a27ce6dac81d98a4a.

Round 2 Foundations F05, Transfer from the literal construction, and Round 1 Possibility, ordered residual lower bound. [Nisan and Szegedy, §1.1](https://web.vu.lt/mif/s.jukna/boolean/Nisan-Szegedy.pdf) recall Boolean polynomial representation. We use rational coefficients, alternating restrictions and optional block rendering. Only the bounded literal oracle is modeled. See literalgrid for the separate disposable native grep correspondence check. No timings. Costs unknown.

## Machine checked

In Multilinear, a signal assigns a rational to each bit word. All claims at dimension n concern words of length n. Each mask indexes a squarefree monomial. Evaluate decomposes its value as the contribution of terms omitting the first bit, plus the remaining terms when the bit is set. Coeff uses the lower restriction and the upper-minus-lower difference. Reconstruct, unique and agree give inverse transforms independently at each length. DegreeLE asks for such a representation vanishing above the specified monomial size. Full proves the coefficient on the all-true mask detects failure of degree n−1. Tensor proves multiplication of top coefficients on disjoint consecutive groups.

The word for one boundary interleaves b assigned and b probe bits most significant first. Test returns the rational indicator of the sum being strictly below 2^b. For the four leading-bit cases the residual functions are one, the smaller comparator twice, and zero. For b=1 the coefficient is −1. Every additional pair therefore multiplies it by −2. Sign gives (−1)^b times 2^(b−1) for b positive and 1 at b=0, using truncated subtraction just in that exponent. ComparatorDegree proves exact degree 2b, including the constant case.

## Challenge

One Sol critic derived the same coefficient by reflection across the accepted diagonal. Another conjectured only alternating signs. TwoBits refutes the latter with coefficient 2. Type review confirmed the strict sum comparator and the zero-bit convention. Replacing it by an unsigned order comparison without complementing an operand changes the coefficient. In bit_degree_control.py independent differences for widths zero through five give 1, −1, 2, −4, 8 and −16. Accepting only even first operands on the diagonal instead kills the top term for each tested positive width. Lean's concrete rational powers were simplified algebraically after direct reduction stalled.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3496 from dcabfe0c1f1bb752ce9e2cc38ed3087af6f9791e1951b6aa92cc4660ca25b194 to e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36. Sync and all 1095 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 940 modules, 4,121 theorems. Dependencies overlap, propext 3900, Classical.choice 3539, Quot.sound 3705, axiom-free 217.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-topdegree/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/bit_degree_control.py
    CHECK_CHANGED_FILES="$(vepo ls e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36 research/lean)" vepo check

Next connect top coefficients to physical files.
