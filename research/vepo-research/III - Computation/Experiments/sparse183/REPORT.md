# Sparse hard budgets require inverse-density feedback

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same simultaneous one-visit groups as waves182, bounded sizes and bounded integral prices. Known graphs and arbitrary hidden masks. Every input and tape must respect s extras beyond live rows plus live components. For growing s≤M/2, the minimax expected unframed regret Θ(√s) from scarce181 can be attained with O((M/s) log s) calls. This is sharp even for worst-input expected depth.

## Lower bound

Use the four-edge example of waves182. Independently in each group let both connectors live with probability b=s/M, otherwise only one uniformly random side. Both leaf rows live. Generate outcomes in inspection order. The first token lives with probability (1+b)/2, and given it the second lives with probability p=2b/(1+b). Exposing first tokens for analysis leaves independent second tokens. As in waves182, an eligible complete commitment requires an unexposed second token. A live second connector without earlier or simultaneous commitment kills the opportunity. Simultaneous candidate commitments cannot exceed unspent slots since all unknown tokens might be live.

Remaining slots R_j after j padded calls, counting only complete commitments, stochastically dominate Binomial(s,(1−p)^j). The expected shortage of complete groups is at most √s by variance. Thus regret O(√s) at stopping time T implies E R_T=O(√s). At j=floor(log(s)/(16b)) the comparison mean is at least s^(3/4) since log((1+b)/(1−b))≤4b. Concentration and Markov imply T>j with probability tending to one. Averaging gives the required fixed input. The correlated connector law supplies a hard distribution over fixed masks. All-mask correctness remains required.

## Variance-sensitive pricing

Adapt [geometric price learning](https://arxiv.org/abs/0911.2974) with a separate dispatch schedule for commitments. Randomly permute groups. The finitely many integer prices give pure policies selecting exactly the margins strictly above their threshold in number and value by root179 and bar180. Let their population mean consumptions and savings be c_j≤K and g_j≤A c_j for constants K,A. Mixing adjacent policies implements fractional acceptance of ties, thus the optimum fractional mean saving at mean cap b on any sample. For the full population this equals the offline mean since s is integral.

On a uniform block of length l let Z_l² be the sum over positive c_j of the squared errors in both means divided by c_j. Policies with c_j zero have zero error. E Z_l²=O(1/l) by boundedness and sampling without replacement. For any data-dependent mixture with population mean consumption C the absolute estimation error in either mean is bounded by Z_l √C by Cauchy–Schwarz. Thus for an empirically optimal mixture from a prefix of t≥1/b groups,

    E C ≤ b + O(√(E C/t)).

This gives E C=O(b) and expected errors O(√(b/l)) on any block, without independence. Compare the empirical optimum to the fixed population optimum evaluated on the training prefix. Diluting the latter to feasibility with the zero-extra policy loses at most A times positive consumption excess. Thus the learned mixture's expected positive population saving deficit and consumption overage are O(√(b/t)). Sol independently gave a split-price proof and a martingale alternative.

## Safe parallel execution

Use a single zero-extra batch of ceil(1/b) initial groups. With t processed and r left, schedule a statistical stage of n=min(t,floor(r/2)) groups, learning once from the prefix. Split it into physical batches of at most h=floor(br/(4K)) groups. If h=0 finish the tail with zero extras. If a batch's worst consumption cannot fit the remaining cap finish the entire suffix using zero extras. Each batch needs only a constant number of calls by pooling symbols at each local depth. Use independent price draws per group. Prefix doubling then residual halving gives O(log s) stages and O(1/b) batches per stage.

First consider the virtual schedule ignoring capacity stops. In each full stage both expected positive consumption excess over bn and expected positive deficit from n times the population optimum are O(√(bn)+n√(b/t)). Indeed the block estimation bound applies also for the next n positions of the permutation. Independent mixture draws contribute O(√(bn)) more by conditional variance, as the expected sum of their consumptions is O(bn+√(bn)) and bn is bounded below at active stages. These losses sum to O(√s) by geometric sizes and n≤t. The initial sample and zero-extra tail cost O(1) in benchmark savings.

If a stop happens within a stage, consumption through that full virtual stage exceeds s−br/4 by monotonicity and the failed capacity test. Its cumulative target is at most s−br/2. Thus br/4 is bounded by the sum of positive full-stage excesses. Charge the entire affected stage and suffix at the benchmark rate ≤Ab per group. This costs O(√s) in expectation. The preceding complete stages are covered by the virtual analysis. This argument avoids paying separate estimation error per physical batch.

## Replay

Python 3.13.12, run python3.13 -B sparse.py all. Seeded direct controller with K=1. Ten trials per case and family, 3256320 row decisions, verified against the offline price curves with cap checks. At 4096 groups, maximums over tested families were 669 batches and 5682 calls for s=64, 238 and 2085 for s=256, and 83 and 783 for s=1024. Even the inactive s=64 family used 4026 calls while saving nothing. Constants matter. The tests establish implementation behavior, not an empirical exponent or timing. No native execution. Next revisit whether the one-visit assumption itself is the source of this cost.
Evidence manifest SHA-256 0aaccf70d72cc99c12163f6996c225931989db7c83ea01ebcb6dcfe2c3519a8a.
