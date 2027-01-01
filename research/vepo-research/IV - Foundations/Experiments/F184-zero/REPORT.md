# A constant message alphabet at the randomized work threshold

Fix a nonempty finite domain X with a required report and separating local deterministic probes priced in positive integers. Let L bound the cost of reading all probes. Use at most R≥1 batches or allow arbitrary feedback. Computation is free. Require all t outputs on X^t. An informed worker supplies one message. A verifier can reject, must never give an incorrect answer under any message and must succeed for at least one message per input. Its hard budget B includes rejected executions. No charge here for learning the message.

Let C be the largest minimum certificate cost, W the minimum worst-input expected cost of an always correct randomized single-task policy, and D the deterministic worst-case optimum. Thus C≤W≤D. For M distinct messages,

* B<tC is impossible. A conclusive transcript restricts to a certificate per copy and a hardest instance can recur.
* B≥floor(tW) suffices with |X|+1 messages or fewer.
* B/t=b<W implies ln M ≥ t(W−b)²/(4K), K=|X|W²+L²/2 when W>0.
* A single message is possible exactly at B≥tD.

Hence for fixed b with budget floor(tb), the vanishing-rate threshold is exactly W. The third bound permits a small constant alphabet even at the rounding boundary. No distribution on real changes is assumed.

## Proof

Remove redundant reads. An optimal mixture of total deterministic strategies exists by finite minimax. By convexity in |X| cost coordinates use support at most |X|+1. For each input vector, running the **same** strategy on every coordinate has mixture average cost ≤tW. Some support member meets the rounded budget. Identify it once. Simulate that policy in parallel across tasks, rejecting before any batch would exceed the remaining budget. In the deterministic case an adversary preserves each component's minimax remaining cost after subtracting each chosen batch's cost. This works simultaneously by the full product and proves additivity, even for adaptive global histories.

For W>0 mix a hard minimax prior for the total strategies with uniform mass η=sW|X|. Choose s=(W−b)/(2K) for 0≤b<W so η≤1. Score only transcripts forcing the report over the legal domain, discounted by exp(−s cost). A partial strategy losing one instance earns at most 1−sW. A total strategy has average cost at least (1−η)W, hence expected score at most 1−sW+s²K by the quadratic upper bound on the exponential for nonpositive arguments.

Under independent copies of this prior, the largest expected score multiplies. Remaining consistent sets and conditional distributions factor at every fixed transcript. The terminal reward factors. In backward induction, discounts and continuation averages factor for every choice of local batches, and so does the maximum. With arbitrary feedback serialize a batch and induct on the number of available probes, updating just the queried component's optimum. Stop early for forced results and score zero for rejection. Each fixed message therefore succeeds with probability at most exp(sB+t(−sW+s²K)). Sum over messages. This uses the [discounted direct product method](https://cs.uwaterloo.ca/~eblais/assets/pdf/direct_product_theorems.pdf) with conclusive transcripts and a prior regularized against partial strategies. The small-discount argument and deterministic simultaneous cover give the operational threshold without assuming generic tightness of a concentration inequality.

## Shared sites

For the local reports of F179 let W_L be the unnormalized randomized value on an open L-box. Write w=sup_L W_L/L^d. For b<w, retain disjoint copies of a fixed block with strictly larger density than b. Fix leftover letters, discard crossing reports and use the positive-rate lower bound at an intermediate density for all sufficiently large boxes. For b>w, choose L with crossing-site overhead 2dh/L below half the slack, where h bounds support diameter. Use one support index across all full blocks and read the boundary and leftover strips, caching duplicates. This costs at most the hard cap eventually, in open and periodic boxes, with constant advice dependent on b. The same bounds with the mixture directly imply convergence of normalized randomized values by additivity on disjoint regions (use independent minimizing priors for total strategies). The argument works for fixed R or unrestricted sequential feedback. At b=w the surface overhead may matter. No equality claim there.

## Explicit rate and two schedules

Sol zero_rate independently supplied the separation from read-once formula evaluation. Consider the OR of two length-two ANDs on all four-bit inputs. This is classical territory for [Saks and Wigderson](https://www.math.ias.edu/~avi/PUBLICATIONS/ABSTRACT/sw86.pdf). A passing pair or a zero in each failing pair proves the answer with two reads. First distinct read in each pair answered one and second zero forces four. Under independent fair orientations of a single zero per pair, the first read misses with probability half, forcing mean cost at least three on any total policy.

Test pairs in order, stopping on the first passing pair, stopping each pair at a zero. Reverse both pair order and within-pair order for a second policy. If both pairs fail, each costs at most three combined. If one passes, one policy costs two and the other at most four. Thus W=3 and **exactly one bit total** suffices for 3t≤B<4t with four waves. No bit is needed at 4t.

For B=2t+k, 0≤k≤t, put P=Pr[Binomial(2t,1/2)≤k]. Each fixed message must find all 2t zeros under the hard prior. The first read of each fresh pair misses independently with probability half even under interleaving (complete any missing trials after stopping). Each miss requires an additional read on success, so M≥1/P. For the upper bound choose independent fair orders of pairs and their entries per copy. On every input the work is stochastically at most 2+Binomial(2,1/2). Two failing pairs give that bound directly. One passing pair gives probability at least half of finishing at two and probability at most a quarter of needing four. Two passing pairs always cost two. Hence independent policy vectors cover each input with probability at least P. Taking ceil((t ln 16+1)/P) vectors gives a simultaneous cover by union bound. Binary entropy therefore gives rate 2(1−H₂(β/2)) at k=floor(tβ).

At k=0 exactly 4^t messages suffice. Guess a zero position per pair. Start with the pair indexed by the XOR of the guesses. If the guessed bit is one, check its companion, accepting only two ones. Otherwise inspect the other guessed bit and accept only two zeros. True inputs can start on a passing pair. False inputs have correct guesses. Take the product strategy. The hard prior gives equality.

## Evidence and limit

Run python3.13 -B check.py. All 16 inputs check the policies and endpoint guesses. The hard cost histograms match through t=8 for the fixed forward strategy. This is a deterministic sanity check. Its 670116 local evaluations exceeded the prospective 600000 by 70116 through omission of the batch multiplier in sizing. Retained in deviation.md, no additional trials here. Inference costs unknown.

Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest ce5e6b34f36f9c73be9851adaaa92d06bc7a8425a6357efbbe6a5f5bb6812a7f.

Next determine how rounds change the one-bit guarantee and whether the alphabet bound can be reduced independent of domain size.
