# Information obtained during execution halves the minimum advice at the probe limit

Use the F155 line with n unit jobs and iid fair answers X_i. When X_i=1, i+1 must start strictly after i completes. A probe reveals a bit to an encoder without completing the job. The encoder sends a single trusted message. Workers see completed answers. All precedence constraints must always hold. Now allow the workers to fall back safely **during** execution, with deadline t=ceil(log₂ n+log₂ log₂ n) required with probability 1−o(1). Count rounds of jobs only. Computation of the advice and decisions is free in this model.

**Theorem.** For k=n/t it is jointly possible to use at most (2+o(1))k probes and (1+o(1))k transmitted bits. Both leading constants are optimal. Fixed shared tables of polynomial size suffice, with polynomial encoding and decoding after table selection. This is an existence argument for nonuniform tables. No practical efficiency or empirical workload claim.

The F154 lower bound of one bit per cut still applies, since each fixed decoder can satisfy all its necessary break guesses and make the deadline with probability at most 2^−(ceil(n/t)−1). A sound break must rely on a probed zero even with late fallback, since flipping an unprobed bit leaves the actions up to the break unchanged. Thus at least (2−o(1))k probes are required by concentration. F155 proves that guaranteeing the deadline at dispatch instead needs twice the advice at this probe limit.

## Encoding backwards

All logarithms below are base two. Round parameters down to integers. Put w=t^(1/2), r=t^(1/8), m=t^(3/8), L=t^(1/8) with the convention that each parameter is rounded separately. End disjoint windows of w edge labels at positive multiples of s=t−(L+2)w below n. There are (1+o(1))k windows. Arrange them in chains of L groups of m windows, using every full chain. For fewer than mL leftover windows transmit all their bits and choose a zero when possible. This costs o(k). The following code treats each full chain.

In the final group sample a uniform r-subset of each window using a fixed public table. Inspect it in descending order, recording the first zero position or ⊥ if all are ones. In each preceding group use its successor's vector of m recorded symbols as an index into an independent table specifying m fresh r-subsets. Rows and windows are chosen independently in the design ensemble. Move backward until the first group. The encoder sends each chain's first vector explicitly. This costs O(k log(w+1)/L)=o(k).

The expected number of probes per window is at most two by geometric tails. Conditional on all later windows the same truncated geometric length law holds even for fixed tables, so the lengths concentrate. Defer repair reads until this stage ends. Each ⊥ has probability f=2^−r. For every such window send the positions and bits in the entire interval including both neighboring windows, through boundaries where applicable. Mark all recorded zeros as early cuts. Encode failure indices explicitly. Even O(t) probes and bits per failure cost o(k) in probability. Use a fallback message if the budgets would overflow. The same repair applies to empty leftover windows. These estimates permit fixed caps with vanishing relative slack.

## What the next vector can communicate

Write C for a cut in one preceding window, averaged over random tables and bits. Once C=c is known and nonempty, jobs immediately after it can run, revealing the suffix to the window end within w rounds. For each candidate next vector, require its selected subset to contain c and all selected positions strictly above c to be ones. This test only uses known observations. If C=⊥ impose no test. The true vector always passes.

For a fresh rival row the compatibility probability at a nonempty position is

    a = (r/w) binom(w−1−Z,r−1) / binom(w−1,r−1),

where Z counts zeros in the revealed suffix. For ⊥ let a=1. Put J=E[−log a]. The key estimate is H(C)−J≤1+o(1).

Sol decode_audit supplied a short proof. Conditional on nonfailure the descending rank has mean R=2−rf/(1−f). Measured from the high end with distance zero at its largest index, the mean distance to the cut is Δ=R(w+1)/(r+1)−1. This follows from exchangeability of the r+1 gaps of a uniform subset. Given the rank and cut, sampled positions above are ones and the unsampled ones are fair. Hence E[Z | nonfailure]=(Δ−R+1)/2∼w/r. The geometric distribution maximizes entropy at fixed nonnegative integer mean by nonnegativity of KL. Consequently

    H(C) ≤ h₂(f)+(1−f)(log(Δ+1)+log e)
         ≤ log(w/r)+1+log e+o(1).
    J ≥ (1−f)(log(w/r)+(r−1) E[Z | nonfailure] log e/(w−1))
      ≥ log(w/r)+log e−o(1).

The second bound uses −ln(1−v)≥v in the product for a. Here log e is the base conversion constant. The proof of this inequality uses the natural exponential base e.

## Decoding forward

For each subsequent vector use an independent random bin map on the (w+1)^m possible vectors. Put ε=t^(−1/32). Flag as erased any vector with self-information above m(H(C)+ε) under the product of the ensemble cut laws. Send this flag and a fixed bin field of ceil(m(max(0,H(C)−J)+4ε)) bits for every vector. For a typical vector, compare all typical entries in its bin using the preceding suffixes. Accept only a unique consistent entry. Otherwise declare an erasure. Every accepted vector is correct if the preceding vector was correct.

In the ensemble a true vector is iid across windows. Its selection uses only later tables and inputs, so the unused rows of the preceding table are fresh even given the true row and its observations. Analyze each stage with its true preceding vector supplied. Both the per-window self-information and −log a on the true observations are bounded by O(r log t) since a positive compatibility includes at least one of the possible subsets. The probability of either atypical self-information or Σ−log a below m(J−ε) is at most exp(−Ω(mε²/(r log t)²)), smaller than every inverse power of t. On the remaining event there are at most 2^(m(H(C)+ε)) typical rivals. Bin agreement and independent compatibility give a union bound of at most 2^(−2mε). This is a [Slepian–Wolf style binning argument](https://web.mit.edu/6.454/www/www_fall_2001/kusuma/slepwolf.pdf) in which the sought message chooses the worker's earlier observations.

There are exponentially many windows in t, so a vanishing per-vector error alone would be inadequate. For each layer across N full chains add ceil(N/t²) erasure checks over a prime field of size between n and 2n for large n. Vector indices fit since (w+1)^m=n^o(1). For check j starting at zero send Σ i^j v_i over distinct chain indices i with v_i their true vector indices. The Vandermonde matrix recovers any erased columns up to the cap after the known columns are subtracted. This is elementary [polynomial erasure coding](https://sites.math.rutgers.edu/~zeilberg/akherim/ReedS1960.pdf). The checks cost O(Lt(N/t²+1))=o(k). By Markov and a union bound over the L layers, with probability 1−o(1) every layer under true preceding inputs stays within its cap. Induction then recovers all vectors. If a cap is exceeded no uncertain cuts are used. Fixed shared tables attaining vanishing failure follow by averaging. Total advice is at most (1+o(1))k.

## Timing and evidence

Run job one and all jobs following authenticated early cuts from round one. Continue launching each unstarted job as soon as its predecessor is finished or its incoming edge is certified absent. In particular, from each newly decoded cut the next w labels become available within w rounds, even if some jobs have finished earlier. All ordinary cuts are released within Lw rounds on success. Gaps between consecutive ordinary windows cost at most s+w, leaving sufficient slack. Across failures the interval from the preceding ordinary cut to the following one is fully recorded, including its left cut. All zeros there are available from round one, so the longest run of ones plus one suffices within these intervals, including boundary cases. This is ≤t with probability 1−o(1) by a union bound. Waiting until decoding ended to start the repaired intervals could violate the deadline. On ambiguity beyond the erasure budget, simply finish remaining jobs in increasing order. Every prior start was safe.

Run python3.13 -B check.py and chain.py. The first verifies compatibility probabilities, small entropy identities, analytic upper estimates and 4008 small release schedules. The second enumerates 4096 words with a tiny two-group table. 1080 decodes were unique and correct, 3016 ambiguous. One modular check recovers a single erased symbol in this toy example. These are local checks, not evidence of a useful finite operating point. Charge 331662 structural units. Inference costs unknown.

Saved f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot changes. EVIDENCE.sha256 digest a69e5abe60884113669240fd2e939f4d104a734c79bdf306c1383f9406daa46f.

Next measure the finite price of allowing workers to decline a deadline after obtaining side information, including a compiler that never exposes an unsafe job.
