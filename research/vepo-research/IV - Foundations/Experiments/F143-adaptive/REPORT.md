# Adaptive reads can violate fractional evidence bounds

Finite independent inputs of full support. Each trial is a deterministic decision tree without repeated queries, returning a nonnegative score measurable from its transcript T_i. Assign a fixed nonnegative weight w_i per trial. For each input vector x and coordinate j require actual read load L_j(x) ≤ 1, summing the weights of readers. Even under this pointwise restriction,

    E ∏ f_i^{w_i} ≤ ∏ (E f_i)^{w_i}

can fail. Drop zero weights throughout.

## Three fair bits suffice

Evaluate a OR (b AND c) in order with short circuiting, and run the two cyclic rotations. Weight each by 1/2. Besides its own tree, a is read after c=0 by the third or after b=0,c=1 by the second. Those conditions are incompatible. Each event has probability 5/8. All succeed exactly on a strict majority, with probability 1/2. Squaring both sides gives 128/512 versus 125/512. Independent copies multiply the violation. The finite check verifies the execution paths and the maximum squared ratio 128/125 among all 15³ assignments of nonempty events to these three four-leaf trees. Sol adaptive_holder proposed the cyclic paths as a barrier to a proof, the lead found the violating event.

Both dimensions are minimal. With at most two coordinates, take the first with constant read load if one exists. Otherwise use the completion below. With two nonconstant trees each weight is at most one. If a coordinate is in both static scopes, some execution includes a common read. Indeed take two paths containing it and compare their common coordinates. Use the earliest shared coordinate on the first path. Prefixes strictly before it on each path are disjoint, so they can be realized together up to that read. The sum of weights is then at most one and ordinary Hölder applies. Disjoint static scopes give independence. Constant trees can be omitted.

## A sufficient condition allowing arbitrary read orders

There is a reveal strategy unrelated to individual trees. At each partial assignment pick a remaining coordinate whose total load is constant over completions of that assignment. Split by its value and repeat until all coordinates are revealed. If such a strategy exists, the inequality holds. This includes constant total loads (Sol's positive result), and trees sharing a common coordinate order with skips.

Write μ for the product law, Q for any tilt, D for relative entropy and W=Σw_i. By the variational formula for log moments the inequality for all nonnegative transcript scores is equivalent to

    Σ w_i D(Q_Ti || μ_Ti) ≤ D(Q || μ).

Indeed apply the bound to the tilt proportional to the weighted product, using the marginal variational inequalities. Conversely use transcript marginal density ratios as scores and apply the joint variational inequality with Q. Zeros follow by limits.

Subtract the left side from W D(Q || μ). The residual is the sum over trials of weighted conditional divergences given T_i. A leaf fixes exactly a cylinder, leaving a product on unread coordinates under μ. Expand each residual in reveal order, retaining already known coordinates as zero increments. At a prefix h of positive Q mass, the chosen coordinate j contributes only for transcripts missing j. Pool the corresponding conditional laws Q(X_j | h,T_i) with masses w_i Q(T_i | h). Their mixture before normalization equals (W−L_j(h)) Q(X_j | h), since the unread mass is constant on that prefix. By convexity the increment is at least (W−L_j(h)) D(Q(X_j|h) || μ_j), including zero mass by continuity. This dominates the increment with coefficient W−1. Sum over prefixes by the chain rule to obtain the claim. The same proof permits a refinement of the trees by extra reads, with weighted copies splitting trials, provided the refined loads satisfy the condition. Original scores ignore extra answers.

To complete a two-coordinate system, ignore constant trees. Trials rooted at the first coordinate always read it, and trials rooted at the second read the first according only to the second value. For each such value raise the weight of those additional reads to the maximum across values, by querying additionally on skipping branches. The available weight is sufficient because every second-rooted trial is available or already counted. Split into copies to realize arbitrary fractions (take the common refinement of finitely many splits). Do the symmetric completion on first-rooted trials. No new load exceeds the original maxima. This proves minimality.

## Scope and replay

[Read-k concentration](https://arxiv.org/pdf/1205.1478) and [fractional matching concentration](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf) use fixed incidence. Here each trial can read all three coordinates. The pointwise incidence condition loses the product bound despite fully independent inputs. Replay with python3.13 -B check.py, deterministic charge 163840 structural units. No software throughput claim. Model costs unknown. Next bound the loss in exponent.

Saved 43bdf413c975c74ad9d6160768ba48ca28e9fca96d3e14e955688998abf05482, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits. EVIDENCE.sha256 digest 455d839dda58c00ecb5958af9c6d94d48896bf32f6edede7c69aa3c6295a9604.
