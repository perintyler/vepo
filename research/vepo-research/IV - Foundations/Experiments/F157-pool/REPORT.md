# The information carried by a probe trace

Use F156's line, t=ceil(log₂ n+log₂ log₂ n), k=n/t, deterministic protocols, fair independent bits and fast completion with probability tending to one. A break before the predecessor reports requires its zero to have been probed. Three different quantities matter here. The set of positions that could ever be probed can be almost the whole line, the set that usually contains nearly all probes can be much smaller, and the set actually touched can encode essentially all answers.

## Recovery from the unordered positions

Let q∼2k be a deterministic cap on distinct probes and P the actual unordered set of inspected positions. Let T be the answer transcript in encoder order. Then

    H(T|P)=o(k),    H(P)=2k+o(k).

If M is the one message with budget b∼k attaining timely completion under the late fallback contract then H(P|M)=k+o(k). Entropy is in bits. Public randomness can be conditioned on.

Partition the n−1 positions into disjoint cells of length t and one possible shorter remainder. Every full cell must contain a probed zero on fast execution, since t adjacent edges cannot all be honored in strict order. The expected number of distinct probes equals twice the expected observed zero count by independence of each fresh answer. Thus it is 2k+o(k). The expected number of zeros beyond one per full cell, counting all remainder zeros as excess, is o(k). Each fresh probe in a full cell after a first zero yields another zero with probability 1/2. The expected total number of such later probes and of remainder probes is o(k).

Given P, simulate the encoder. Predict zero when the next selected position is the last remaining member of its cell in P, otherwise predict one. Errors are bounded by twice the count of later probes, plus cells lacking a probed zero and probes in the remainder. The expected number is o(k). A length-q padded error vector reconstructs the stopped transcript by correcting predictions as the simulation goes. Subadditivity and concavity of binary entropy give o(k) bits for this error vector. The stopped uniform transcript has entropy equal to expected length, and P is its function. This proves the first assertions. Each message is a function of the transcript and the F154 prediction argument bounds the fast probability mass on each message by 2^(−k+O(1)). Conditioning on fast execution gives H(M)≥k−o(k). Combine with b∼k and H(T|P)=o(k).

## Hard restriction on possible probes

Suppose exactly r positions are excluded in advance. Even with unlimited other probes and communication the best choice of exclusions permits timely execution with probability tending to one iff

    t − log₂ n − tr/n → +∞.

The initial R/k divergence guess in PLAN.md was insufficient for a hard cap R on accessible positions. Sol support_limit independently found the threshold. Evenly space exclusions by successive differences of floor(ir/(n−1)). At most tr/(n−1)+1 are missing from any length-t window, so the union bound proves sufficiency. Send all allowed zeros as cuts.

For necessity let d_i count exclusions among the t positions following i, 0≤i≤n−1−t. For each eligible i (allowed or boundary 0) count the event that i is a usable zero (automatic at 0) and none of the next t positions is a usable zero. Failure is exactly a positive count. These events are incompatible at distances up to t and independent farther apart, so the variance is at most the mean μ. Failure probability is between μ/(1+μ) and μ. Thus μ=o(1) is required.

Write L=log₂ n. By monotonicity it suffices to treat r=O(n log L/t), since larger exclusion sets can first be reduced to twice the proposed leading scale. There can be no t consecutive exclusions. Assign each start to the preceding eligible start including itself. At most t are assigned to one, and moving forward past excluded positions cannot increase d. Since each eligible start contributes at least 2^(d_i−t−1) to μ, starts with d_i>5 log₂ L number at most 2t 2^t μ/L^5=o(n/L³). Their total d_i is o(n). Other excluded starts cost ≤5r log₂ L=o(n). Since all starts sum to tr−O(t²) up to boundary loss, the average d_i on eligible starts is ≥tr/n−o(1). Jensen now gives μ≥(1−o(1))(n/2) 2^(−t+tr/n−o(1)), proving necessity. This extends ordinary [long-run analysis](https://dornsife.usc.edu/msw/wp-content/uploads/sites/236/2023/09/msw-090.pdf) to a designed subset of candidate positions.

## Rare exceptions

Allow o(k) probes outside a fixed pool of R positions in probability. Now R/k→∞ is necessary and sufficient for a designed pool, even with q∼2k and b∼k under late fallback. If R/k is bounded along a subsequence, a positive fraction of disjoint cells have bounded pool counts. Independently a positive fraction of those lack a usable pool zero with high probability, requiring Ω(k) outside probes.

For sufficiency run F156 with w=floor(min(√t,R/(3k))), r′=floor(w^(1/4)) sampled positions per window. Put all windows in the pool. The concentration, overhead and rate arguments remain valid as w→∞, with r′≤t^(1/8). The mean rank asymptotics and f log w→0 for f=2^(−r′) still hold. The repair changes because ft need not vanish. Send a sparse list of failed window indices by enumerating subsets of at most a vanishing fraction of the windows, requiring o(k) bits by the binomial bound. Probe and send their full w bits. This has expected cost O(kwf)=o(k). For a completely empty window find and send the closest zero on either side, or the boundary, using unary distances. These searches have bounded expected length conditional on that window being empty by independence. Any exceptional tail windows can be handled explicitly as in F156.

Release all repair zeros immediately. A gap longer than the regular spacing plus w contains a complete window. Such a window must be empty and the bracketing zeros or boundaries are known from dispatch. Hence even this gap is safe by the same longest-run argument. All exceptional probes and bits together are o(k) in probability. Use deterministic budget caps with vanishing slack. The converse in PLAN.md based on biased simulation with a finite multiple of k fixed probes is superseded by outright infeasibility at that size.

## Replay

Run python3.13 -B check.py. Exact failure and second moment checks enumerate all access masks through n=10 and balanced examples through n=2048. Excluding 546 evenly spaced positions at n=2048,t=15 gives failure about 0.307. The first-zero search example with three four-bit cells leaves conditional transcript entropy 0.375 bit. Charge 262800 structural units. Costs unknown. Saved f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits.

EVIDENCE.sha256 digest 821c5d4b094e17a6b5e3be737115b22902284ef3f251722d8a043d83f0aa8db6. Next measure the number of adaptive waves needed to acquire the cuts themselves.
