# Discovery and communication when dispatch certifies the deadline

Use the F154 line with independent fair bits. The encoder can now see only individual answers from at most q adaptive probes. Probes reveal branch labels without completing the jobs. It sends at most b bits to an adaptive scheduler. Every message used for fast dispatch must guarantee safe completion in t rounds on every input on which it is sent. A separate message chooses a safe slower schedule. Require fast dispatch with probability 1−o(1). Set t=ceil(log₂ n+log₂ log₂ n), k=ceil(n/t)−1.

**Result.** Necessarily q≥(2−o(1))k. At q=(2+o(1))k, exactly (2+o(1))k advice bits are needed to first order. More generally with q/k→α finite, α≥2,

    b/k ≥ α−(α−1) h₂((α/2−1)/(α−1))−o(1),

where h₂ is binary entropy in bits. Thus approaching the unrestricted rate b/k=1 requires q/k diverging. Tightness at every intermediate α is open here. The model assumes deterministic sound protocols, or public coins with soundness for each seed. Costs do not include scheduling computation.

## Proof by biased simulation

Pad the deterministic encoder to exactly q distinct probes, suppressing duplicate queries. Its transcripts are equally likely, each fixing a cylinder of q bits. The number z of observed zeros concentrates at q/2. Every break (successor starts no later than predecessor) must use a probed zero. Otherwise change that unprobed bit to one. The message and observed history before the break decision are unchanged. This violates soundness. At least k breaks are needed, proving the probe lower bound.

For each fast message independently simulate its decoder. At the completion of a job whose successor was already dispatched in that or an earlier wave, supply zero. For every other edge toss a fresh coin with zero probability δ in (0,1). This is a probability law, extending the decoder arbitrarily after inconsistent histories. A cylinder assigned to the message has mass at least

    δ^(z−k) (1−δ)^(q−z).

Indeed for each completion at least k probed zeros were forced for free. All unprobed bits are ordinary tosses, whose factors sum to one over the completions. This simulation handles arbitrary adaptation of worker order without revealing the encoder's probe set. The cylinders are disjoint. Sum over typical transcripts for this message and then use that a 1−o(1) fraction of the 2^q transcripts are typical and dispatched. Taking δ=(α/2−1)/(α−1) gives the claimed logarithmic bound. At α=2 take any fixed δ and then let it tend to zero. For finite α the bound exceeds one since the entropy argument is strictly below one half.

## Matching minimum-probe scheme

Use disjoint windows of width w=floor√t ending at multiples of t−w, omitting the endpoint n. There are m∼k windows. Probe each through its first zero or exhaustion. Send exactly those prefix answers, which parse without delimiters. The summed lengths have mean at most 2m and variance O(m) by geometric tails. For each empty window probe and send the segment through both neighboring windows, extending to boundaries if needed, as in F154. The expected additional cost is O(mt2^(−w))=o(m) for either resource. Place one cut per successful window and use every recorded zero in repaired intervals. Check all gaps before dispatch. Failure requires a run of t ones or exceeding a budget cap. Both have vanishing probability with caps (2+o(1))k set using concentration and Markov. Use a reserved fallback signal and pad the advice to fixed length.

This separates advice with known answers from [the usual string guessing comparison](https://www.sciencedirect.com/science/article/pii/S0304397514004307). The information used to find breaks has its own communication price. Sol probe_advice identified the need to distinguish a certified deadline from fallback allowed after some early execution. On the latter contract uncertain positions can be disambiguated by worker answers, and the biased simulation argument no longer applies to whole cylinders. That is the next problem.

## Checks

Run python3.13 -B check.py. Over 160 seeded small decoder and encoder designs at n=5,t=3, normalized simulation and cylinder bounds passed, including 288 sound-cylinder checks at two biases. 64000 charged structural units. Inference costs unknown. Saved f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot change. EVIDENCE.sha256 digest 2f5b173e3732b008a9e24816d61e6dc6fd33ebf268d9d38ee2ab90397b14a0d9.
