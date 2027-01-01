2026-12-19T17:21:18Z
# Independent paper challenge

One assignment. Model inference usage unknown. No computations or external sources were used.

## Every pair of feedback policies fails for m at least 2

Encode bulk and scout as 0 and 1. A false negative is a 0 prediction on a 1 outcome, and a false positive is a 1 prediction on a 0 outcome. Simulate the two deterministic policies on the same prefix. As long as both are within budget, output 1 if at least one predicts 0, and output 0 otherwise. Every 1 charges at least one false negative. Every 0 charges each policy one false positive.

If both policies exceed budget together, the word can be extended arbitrarily. Otherwise, the first policy to exceed budget does so on its (m+1)st false negative. At this point write b for the shared false-positive count and j for the survivor's false negatives. The prefix length is at most b+m+1+j. Thereafter contradict the survivor's prediction in each round. It must exceed a budget after at most 2m-b-j+1 further mistakes.

Thus the two policies fail within 3m+2 rounds. If no failure had occurred by then, the first phase would still have at most m zero outcomes and 2m one outcomes, a contradiction. Since 3m+2 is at most 4m for m at least 2, no adaptive family of size two covers. The adversarial choices generate one fixed counterexample word for each fixed family. This leaves families of size at least three open.

## Fixed-family comparison

A mixture over input weights yields an elementary polynomial lower bound. Choose integer d uniformly from 0 through floor(m^(2/3)), then choose a uniform word of weight w=2m+d. A fixed prediction word of weight k=2m+e has expected false negatives m+(d-e)/2-de/(4m) and expected false positives m+(e-d)/2-de/(4m). Each count has variance at most 4m by the hypergeometric variance formula.

With r=|w-k|, the larger mean exceeds m by at least r/2 - d(d+r)/(4m), hence by at least r/4 - m^(1/3)/4. For r larger than 2 sqrt(m), this excess is at least r/8. Chebyshev bounds the success probability given w by min(1, 256m/r^2) in that range. Summing over w contributes O(sqrt(m)) uniformly in k, counting the near weights with the bound 1 and using the inverse-square tail for the rest. Dividing by the number of weights bounds each prediction word's mixture success probability by O(m^(-1/6)). A union bound requires Omega(m^(1/6)) fixed policies.

The weight mixture argument uses concentration around a mean computed for fixed k and a fixed set of prediction positions. It does not supply an adaptive-family bound.
