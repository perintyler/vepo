# The marginal transition for ambiguity four

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

## Machine checked

Occupancy.Marginal.Transition. Let T≥64 histories, b any natural batch size, w_i=(T−i)^b and L=min(T, floor(w_1/w_4)). At fixed 1/4 relative error and success at least 2/3 on each instance, the worst-case number of iid reports plus one has order L when maximum multiplicity is bounded by four. A report contains the sampled word, its zero-based position in the balanced enumeration and its multiplicity. The target in Lean is the marginal multiplied by T^(b+1).

* scaleUpper uses 48L reports for all such populations from M175 and M176.
* menuLaw constructs two binary menus with common T, exact word support, maximum attained multiplicity four and equal occupancy at batch two, equivalently equal collision probability. Each menu has T sites choosing a long binary word of length d+1 or one false bit. Only length T+d is retained, for a common positive d. Any single estimator on n iid reports with independent uniform nonempty finite seed list, successful on both, satisfies L≤16777216+240n. The side information can be supplied because it is common. Direct access to the menu, chosen positions and arbitrary output lengths are outside this model.
* In the late branch w_1≥64w_2, obstruction and scaleLower give L≤240n on lists, transported by representationPair, mapped and simulate. Otherwise w_2^4≤w_4 w_1^3 implies L≤64^4, so the early example can be identical on both sides. There is no positive sample lower bound from the early branch. The additive constant is loose.

Use D=floor(4T w_4/w_1)+1 copies of ten positions on four labels with counts (2,2,2,4) versus (1,3,3,3). Using one more on exact division than the proposed ceiling keeps both required inequalities. Fill T−10D positions by common quadruples and at most three triples, with at least one quadruple. conflict separates quarter intervals. The common reports agree on those first T−10D positions, hence T≤30nD by M173. The long-word encoding preserves all report distinctions. This extends the rare mass construction of M174 to intermediate b, with a matching upper order via the range inequality in M176, compare [Newman, Kantorovich’s inequality, equation (1)](https://nvlpubs.nist.gov/nistpubs/jres/64B/jresv64Bn1p33_A1b.pdf#page=1).

Sol independently challenged rounding and scale. Fresh type review confirmed the scope including the early slack. transition_control.py checked 194 late and 582 early settings, Lean world outputs and an intermediate example at T=2^26, b=5T. Outward-rounded integer intervals enclose w_1/w_4 between 3269019 and 3269020 there. No tests of Vepo itself, no optimal constants or bit cost guarantee.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3553 from 76c720f5d68e4c65455aff8bdbfc440a628251c64e0eea786e05af65fc699339 to 96656e650e2a9d4867cc82f577d8a6c166bb221ef1f32f4f475c04cf1ba9d183. Sync and all 1265 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,086 modules and 4,619 named theorems. Overlapping counts propext 4389, Classical.choice 3998, Quot.sound 4177. 225 axiom-free. Both controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-transition/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/transition_control.py
    CHECK_CHANGED_FILES="$(vepo ls 96656e650e2a9d4867cc82f577d8a6c166bb221ef1f32f4f475c04cf1ba9d183 research/lean)" vepo check

Next allow adaptive stopping.
