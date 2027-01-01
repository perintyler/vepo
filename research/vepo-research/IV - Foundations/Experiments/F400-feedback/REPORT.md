# Feedback multiplies the information that workers can extract

Saved 99e7a9fe9475a2849873654cc97027738536dbef04611c16ce4a6827c1348bc7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c17454e839dfdbb6b5297860f78f4e76e0f7f4378676df563260e20b17bf9d08. Consider F399's binary posterior split family. Centers t_i=1/4+(2i+1)/(4N), i=0..N−1, split radius h=1/(8N). Each B_i has two equally likely readings giving posteriors t_i and 1−t_i, A_i splitting the first evenly at t_i±h. Each score is a signed optimal decision difference with adversarial absolute error ≤δ=1/(1024N²). Identify the hidden i. Predetermine q_j worker slots per round j. Each worker can query one arbitrary finite reward menu at one prior. Answers arrive between rounds.

**Theorem.** Put P=Π_j(1+q_j). Success with constant probability requires P−1=Ω(log N). A deterministic strategy succeeds for P−1≥log(N)/log(3/2). Thus one round needs Θ(log N) workers, fixed R rounds need Θ_R((log N)^(1/R)) workers per round, and one worker needs Θ(log log N) rounds. This is a statement about the split family, not an upper bound on general adaptive tomography.

## Necessity

Round the score down to a multiple of δ. F399 gives nonnegative integer responses summing across i to at most h/(2δ)=64N per query. Under a uniform hidden index, conditioned on the random tape and prior transcript, the remaining m indices are uniform. One response has conditional mean ≤64N/m. An integer variable on nonnegative values with mean μ has entropy ≤1+log(1+μ) by comparing with a geometric law of that mean via nonnegative relative entropy. Use natural logs. See [Cover and Thomas, entropy bounds](https://samfinlayson.com/files/notes/Cover_and_Thomas_ch2_entropy.pdf).

Write D for expected log(N/m), initially zero. Subadditivity and the chain rule imply D_new ≤ (1+q_j)D+q_j K with K=1+log(65). Hence D_final≤K(P−1). Success p implies D_final≥p log N−log 2 by conditioning on the correctness bit and bounding remaining entropy on failure by log N. Sol feedback400 independently gave this argument. This lower bound holds even if some workers stop early, using padding.

## Sufficiency

With m candidates choose radix b=floor(4N/m). Assign balanced labels among b^q words of length q in the current round. Each worker receives a vector of integer digits z_i in [0,b−1], zero outside the candidates. Its sum is ≤4N. Use the uniform prior and convex score

    f(x) = Σ_i (12δ z_i/h) max(x,t_i).

The weights sum to ≤3/8. This is a valid menu by summing the individually chosen actions with the displayed weights. Only N+1 affine pieces are needed. The gap at i is 3δ z_i by disjoint tents. Nearest integer rounding after division by 3δ recovers every digit under the noise bound.

At most ceil(m/b^q) candidates remain. If this exceeds one and q≥1, log(N/m) increases to at least (q+1)log(N/m)+q log(3)−log 2, using b≥3N/m. Iteration proves sufficiency, since unresolved m≥2 implies log(N/m)<log N. The strategy reallocates all curvature to surviving hypotheses. For fixed work and rounds the product favors balancing slot counts, by the two-factor inequality.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Exact menu responses at both noise endpoints and zero verified up to 27 candidates. Integer recurrence checked for 2..512 and all four-round allocations from one to three workers. At nominal N=2^128 the construction uses 64 workers in one round, eight per round in two rounds, four per round in three rounds, or seven serial rounds. These large counts use the recurrence only. 707824 units with replay. Inference unknown. Next derive exact finite capacity including limits on menu size and the closed noise intervals.
