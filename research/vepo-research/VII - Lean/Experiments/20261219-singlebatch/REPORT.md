# What one exact forecast can reveal

19 December 2026. Extension of verified Round 16 Foundations, occupancy definition and exact forecasts. foundations.md SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Builds on the population and cache interpretation frozen in 20261219-occupancy.

## Decisions

A single exact expected distinct-output count D_b can determine all multiplicities, even with no ambiguity bound apart from the known positive number T of equally likely indexed histories. Draw independently with replacement. Set K=⌊T/2⌋. A sufficient test is

    (K+1)(T−1)^b < T^b.

For example take any b≥Tm with 2^m>K+1. The integer decoder uses N=T^b D_b. It first computes the number of distinct outputs as the floor of N divided by T^b−(T−1)^b. Subtract N from that count times T^b. The residual sums missed-output counts. At multiplicity i from 1 to T−1 divide by (T−i)^b, taking the integer quotient as the number of labels of multiplicity i and keeping the remainder. The final bucket is the remaining number of labels.

The sufficient test persists as b increases. **Separation by a single forecast can disappear and return.** With T=8 it holds precisely for b≥3 except b=5. At that exception the partitions 3+2+2+1 and 4+1+1+1+1 both give 95588/32768. The general test first certifies b=13 here. The effect concerns one selected forecast. Collecting more exact measurements while retaining old ones cannot erase information.

This is sensitive to precision. At T=4 take 2+2 versus 3+1. For every p≥0, b=4(p+2) meets the sufficient test, but both forecasts truncated to p binary fractional digits give the same code 2^(p+1)−1 after multiplying by 2^p and taking the floor. Thus no fixed such precision suffices uniformly in b. No assertion is made about the least sufficient precision at a fixed batch size.

## Machine-checked map

Separation in Occupancy.Single establishes the adjacent power ratios by cross multiplication. large uses twice, a discrete Bernoulli inequality, to prove the explicit batch bound. ResidualSum.doubles bounds the number of repeated keys by K. FirstDigit.extra bounds the excess above the leading estimate by K(T−1)^b because singleton outputs contribute no excess. cardinality proves the first integer quotient. Digits.room bounds every later remainder by strictly less than the divisor. invariant tracks residual and remaining count. recover decodes every positive bin through T. The decoder does not use label identities. OneForecast.singleLaw gives equality of exact numerators iff histogram equality even for different label types with decidable equality. everything transfers equality to every other batch size. All numerator statements use the exhaustive ordered draw semantics from Draws and CountKeys. Precision.close establishes the truncation control by integer arithmetic.

Occupancy.Check.catalog enumerates possible counts in descending order of multiplicity and recurses on the remaining mass. included shows every valid histogram maps to an entry. sound converts a passing pairwise check to separation. It needs no completeness of rejected checks. Reversal supplies explicit opposing witnesses. Eight.eight covers every natural b. The kernel checks b=3,4,6 through 12 directly, and Enough at 13 once. later covers all greater sizes. For 0,1,2 the pair 3+2+1+1+1 and 2+2+2+2 collides. An initial choice of 3+2+2+1 against four pairs at size two failed in the kernel and was corrected. The earlier realization proof converts finite integer histograms to occurrence lists, and even allows binary menus of variable lengths.

## Evidence and limits

A fresh Sol sharpened the sufficient bound by separating repeated outputs in the first division. A separate Sol checked the types of the decoder and eight-history classification including the restricted meaning of truncated precision. Costs unknown. [Haegeman et al.](https://arxiv.org/abs/1302.3753) study limitations of estimating richness and diversity from samples. The present input is a noise-free integer forecast at a known scale. The decoding proof offers no sample complexity, approximation, bit-cost or acquisition guarantee. For example an exact numerator may be large enough to make this use of a single forecast unattractive in practice. No priority or native sampling claim.

decoder_control.py independently enumerates 28,628 partitions over T=1 through 30. It checks the decoder at the first certified size and the explicit bound. It tests every positive b up to the first certified size for injectivity, using later for the interpretation beyond that point. Several first injective sizes precede a failure, including T=8,14,16,17. The eight-history classification was also replayed for 0 through 50. Exact truncation controls pass through p=1000 at the seven selected precisions. The code depends only on standard Python integer operations.

## Replay

Slot 29, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6 at launch. Guarded vfr-1219-lean op 3178 from 3e731bbf386ebbb30e7cf90b6d32ba74b673ec0cca4fc99c1672e551e12974ac to 4f4a73a0d76185beb8ebd8519da6beadecb291c53948a6489a9969350d52ccff. 199 paths verified by mode, bytes and full revision. Scoped cargo fmt passed with inherited host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-singlebatch/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/decoder_control.py
    CHECK_CHANGED_FILES="$(vepo ls 4f4a73a0d76185beb8ebd8519da6beadecb291c53948a6489a9969350d52ccff research/lean)" vepo check

Lean 4.37.1 clean replay of 160 modules and 890 named theorems. 78 axiom-free. Overlapping counts propext 811, Quot.sound 749 and Classical.choice 700. Main results use these standard axioms. Next link occupancy equality under refinement to detection of unsafe reuse in history contracts.
