# Full historical runs and the value of a fixed batch

Saved 226a25bdc50cd3d3324efbb737c0a55dc8075d9d0307abd355b1df0e48065e96, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence b74a358910d548e2cae80e8cf2dc27152b00f1a4a5d4bc6ed1e058eb3dd57b7e.

Let C_B(x) indicate that the known Boolean function is constant on every completion of x restricted to B. Assuming iid full historical rows and independent columns with unknown full support probabilities, choose |B|=b to maximize E C_B for a new row. Require additive regret at most ε with probability .9 over histories and algorithmic randomization. This is an information bound with no runtime constraint. Count entire rows, each of which supplies n bits.

## One estimate per batch

With h rows, evaluate C_B under the product of empirical column marginals. Randomly permute rows independently in each column. Conditional on the original observations the average score over the shuffled rows has conditional expectation equal to the product estimate. Unconditionally the shuffled table still has iid rows with the original law. Thus the exponential moment of the centered product estimate is bounded by that of an ordinary sample average by Jensen, at most exp(t²/(8h)) by the bounded-variable inequality. Both tails at radius r are together at most 2 exp(−2hr²). Take r=ε/2 and union over M=binom(n,b) batches. Maximizing the estimate succeeds for h≥2 log(20M)/ε². No smoothness or read-once structure needed. Empirical zeros and ones still require testing all completions. If a planner needs interior probabilities, clipping within η costs at most nη per score by coupling. Use twice the total estimation radius plus additive planning loss for regret.

This application uses the [product-form estimator of Kuntz et al.](https://www.turing.ac.uk/sites/default/files/2022-07/kuntz2021_article_product-formestimatorsexploiti-3_0_0.pdf). With correlated columns direct empirical scores retain the same tail bound. The product method can fail even with unlimited histories. For OR of three, put mass .45 on 110, .35 on 001, .19 on 000, and .01 on uniform noise, writing variables in input order. The product chooses the first pair with actual score 183/400 against 323/400 for either other pair.

## Read-once lower bound

For 0<ε≤1/128 put s=min(b,n−b). For b≤n/2 let m=n. Otherwise let m=2s. Use an OR on m candidates conjoined with all n−m remaining mandatory inputs whose total failure probability is at most 1/32. Uniformly hide s high candidates. Let a candidate succeed with probability 1−exp(−a/s), where a=1+128ε for high and 1 otherwise. All probabilities are interior. Gates can be binary. If rational priors are required approximate by continuity with slack in constants.

Skipping any mandatory input precludes forcing true, and can certify false with probability at most 1/32+exp(−2). Querying all mandatory inputs plus the s high candidates gives at least (31/32)(1−exp(−1)). Among batches including every mandatory input, missing t high candidates incurs loss at least (31/32) exp(−2)·128ε t/s >16ε t/s for t>0. Indeed failure of any mandatory check already forces false, otherwise an unqueried OR candidate prevents forcing false. Hence on success recover the hidden subset to at most s/16 misses.

Compare the joint experiment including the hidden set and algorithmic coins to a reference with all candidates low, leaving the hidden set independent uniform. KL per row is at most 128² e ε²/(1−exp(−1)), using KL≤χ² for each of s changed Bernoulli variables and 1−exp(−1/s)≥(1−exp(−1))/s. Under the reference any estimated s-set (arbitrary on skipped mandatory inputs) has probability at most exp(s H(1/16))(s/m)^(15s/16) ≤ exp(−.59s log(m/s)) of this recovery. Here H is binary entropy in nats. Union bound over subsets of ceil(15s/16) specified members. This gives a direct [approximate Fano type argument](https://arxiv.org/abs/1602.03647). Map both laws to the indicator of recovery. Binary KL from probability ≥.9 to probability ≤exp(−u) is at least .9u−H(.1), a positive constant times u for u≥.59 log 2. Data processing yields h=Ω(s log(m/s)/ε²).

Consequently the prediction holds for b≤n/2 up to universal factors, and for n−b a constant fraction of n. When k=n−b is small the read-once lower bound is Ω(k/ε²), leaving a factor log(n/k). Sol rate304 showed even zero samples can suffice for a single wide AND or OR with k=1 and n sufficiently large. See review.md. This limits that construction. It leaves general read-once gates open.

## Checks

Python3.13 -B offline.py in this folder reproduces first.txt. All 20 three-bit monotone functions and six proper nonempty batches at h=3, 7680 column-count panels, 432 strict conditional square improvements, plus hard-family numeric inequalities through n=64 at three tolerances. Two runs reserve 288480 of 1200000 units. Inference unknown. Next ask whether reuse of inputs changes the lower bound near full coverage.
