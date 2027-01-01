# Bounding the marginal from the score range

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

## Machine checked

Occupancy.Marginal.Mean.Ratio.upper. Let T be the known number of histories, b any natural batch size and k<T a known upper bound on multiplicities. For w_i=(T−i)^b the scaled target is S, the sum of w_m over all histories of multiplicity m, counting each history separately. gainLaw relates this to T^(b+1) times the expected number of new outputs from the next draw. Each iid observation reports word, position in the filtered list starting at zero and multiplicity. Estimate S by T times the sample mean of observed weights. With R=w_1/w_k and any positive n≥12(R−1)²/R this succeeds at inclusive relative error 1/4 with probability at least 2/3. The upper uses only multiplicity from each report.

For weights in [a,c] with 0<a≤c and square sum Q, interval sums (w−a)(c−w)≥0. Completing a square gives 4ac(TQ−S²)≤(c−a)² S². This is the classical Kantorovich bound, compare [Newman, Kantorovich’s inequality, equation (1)](https://nvlpubs.nist.gov/nistpubs/jres/64B/jresv64Bn1p33_A1b.pdf#page=1), applied by taking squared norms relative to the population mean. The new step here specializes it to reported marginal scores and plugs it directly into M175 varianceLaw. No division or floating point in the proof.

free supplies a deterministic zero-draw estimate 3 T w_1/4 when 3w_1≤5w_k. zeroDraw proves iff for lists of natural labels when k divides T>0, including k=T. Both endpoint populations exist by blocks. The condition may be unnecessary when divisibility fails or additional side information is supplied. No sample optimality follows from failure of the second moment test.

Sol suggested the sharp variance inequality and the threshold. Fresh type review confirmed the endpoint and probability qualifications. ratio_control.py checked 34118 bounded laws, 144 zero-draw endpoint settings and 57 short sample cases. No Vepo randomness, bit cost or runtime conclusion.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3553 from 76c720f5d68e4c65455aff8bdbfc440a628251c64e0eea786e05af65fc699339 to 96656e650e2a9d4867cc82f577d8a6c166bb221ef1f32f4f475c04cf1ba9d183. Sync and all 1265 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,086 modules and 4,619 named theorems. Overlapping counts propext 4389, Classical.choice 3998, Quot.sound 4177. 225 axiom-free. Both controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-scoreratio/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/ratio_control.py
    CHECK_CHANGED_FILES="$(vepo ls 96656e650e2a9d4867cc82f577d8a6c166bb221ef1f32f4f475c04cf1ba9d183 research/lean)" vepo check

Next seek the matching lower envelope at cap four.
