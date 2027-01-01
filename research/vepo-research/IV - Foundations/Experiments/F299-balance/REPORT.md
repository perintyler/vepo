# Exact balance preserves a linear loss in investigation order

All inputs are independent fair bits. Take f from F298 with n main bits, threshold n/4 and b auxiliary pairs, b least with (3/4)^b≤n^−2. Take the dual g(y)=1−f(1−y) on entirely separate bits. Two further bits a,z select the output

    00 ↦ 0,    10 ↦ f,    01 ↦ g,    11 ↦ 1.

This monotone Boolean function H is exactly balanced. Determining both selectors then using F298's pair strategy or its dual costs at most 2+(6+1/n)/2 probes in expectation. Both conditional maximum influence and maximum real polynomial incidence nevertheless cost at least n/32 in expectation, with arbitrary tie rules. As in [most-influential decision tree induction](https://arxiv.org/pdf/1911.07375), the score is recomputed on restrictions. Here exact certification is required.

## Proof

Let p=Pr(f=1)>1/2. The selector influences are p and 1−p. Each nonselector influence is one quarter of its component influence because its component matters on precisely one branch. A component bit has influence strictly below 2(1−p) since even the rare outcome has a two-endpoint fiber in that coordinate. Thus both selectors outrank all internal bits. After a=1, z OR f remains. The z influence is 1−p, and other influences are half their component values. The greedy rule takes z. On a=1,z=0 the first n/8 further probes must be main bits by F298.

Write F,G for the polynomial term counts of f,g. Their constant terms vanish. Expanding H=af+zg+az(1−f−g) gives selector counts 2F+G+1 and F+2G+1. All other counts are twice the corresponding component counts. Some selector must be chosen first. On a=1,z=0, querying z first leaves af and a then strictly dominates. Querying a first leaves z OR f. In that case f's term counts double and z occurs F+1 times. F298's residual comparison still forces main bits first because the threshold incidence exceeds half of F+1 for the first n/8 probes. Sol balance299 independently checked both selector orders. The indicated event has probability 1/4.

## One wave

For sufficiently large n, h=2+4b<n/4. The optimal fixed batch of size h resolves the exact outcome with probability 1−(3/4)^b/2. Take both selectors and all auxiliary pairs. On each mixed branch a successful pair, or its dual, certifies the output. Even giving the selectors away, no h probes can resolve the threshold in either direction on either block. When the auxiliary bits fail to certify the mixed branch, completions giving both threshold outcomes remain.

Both static rankings instead succeed with probability 1/2. The influences put both selectors first and main bits ahead of auxiliary bits on either block by F298 and duality. For incidence let L=Σ_{j<n/4}binom(n,j), so F=(2^n−L+1)2^b−1 and G=L·3^b. The binomial tail L/2^n decays exponentially (apply Markov to 2^(−number of ones)), while b=O(log n). Hence G=o(F). A main bit of f has H incidence F+1+2^b(binom(n−1,n/4−1)−1). This exceeds any auxiliary incidence and is less than F+2G+1. Thus both selectors and only main bits fill the batch asymptotically. No mixed branch gets certified. At n=1024 the 198-check alternative succeeds with probability about 0.999999622.

## Checks

Run python3.13 -B corrected.py. Three 14-bit truth tables verify the expansion and exact balance, and the script tests residual inequalities through n=2048. The first score check erroneously used half the component influence instead of one quarter before observing either selector. Retained check.py, first.txt and AMEND.md. Charges 245760+785313. Inference unknown. Saved 20ffd1dec5291017ce9c4dd290c67da9d32d3cc65519053f653b38244d393e29, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest bed4a7854bad24ea02a4c88110ef8d9a8f2fbc8e8771d132385ae26df4abd384.

Next compute optimal or provably near-optimal batches from whole completion probabilities, including the tradeoff between certifying success and certifying failure.
