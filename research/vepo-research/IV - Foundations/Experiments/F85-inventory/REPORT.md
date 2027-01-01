# A quadratic menu has a different entropy law

A finite prior on states, deterministic binary jobs, k queries on any path. Write A for optimal adaptive transcript entropy and B for optimal joint entropy of k jobs fixed in advance, in bits. Restrict the entire menu to at most k² jobs. With L=log₂ k, D=log₂ L, as k grows,

    (L/k) sup_(B>0) A/B = D − 2 log₂ D + O(1).

F81 without a menu cap yields a much larger gap, about k/D. A quadratic inventory still beats the k/L order from balanced binary search. The lower example uses three waves.

## Reused tests with biased answers

Use floor(LD) uniform contexts, d=ceil(log₂(LD)) context identifier bits and m=floor(k/D) possible uniform exits per context. Provide one indicator test for each of the M context-exit pairs. Assign the pairs evenly to k panels (loads differ by at most one). Provide b=k−m−d payload tests per panel. Each returns one of b independent Bernoulli(p) bits if that panel is active, zero otherwise. Here p=D²/L and the bits are independent of both labels. Total jobs d+M+kb≤k² for large k. Adaptive entropy is at least b h₂(p) by identifying context, testing all exits there and then reading the active panel.

Outside the d identifiers the largest positive-answer probability is at most p ceil(M/k)/M for large k, since M∼kL. By entropy subadditivity,

    B ≤ d + (1+O(1/L)) p [L + log₂(1/p)+O(1)] = D²+O(D).

Since b/k=1−O(1/D) and h₂(p)≥p log₂(1/p), the normalized ratio is at least D−2 log₂ D−O(1). A panel is reused across different exits. Making its replies rare keeps fixed-list entropy low while retaining many informative outcomes once its address is known.

## Upper bound, including rare inputs

Assume 0<B≤2L as A≤k handles larger B. Remove repeated tests on any path. Use F81's decision-node weights w=u h₂(v/u) for parent mass u and smaller child mass v. Take the jobs at the largest m=floor(k/D) weights, deduplicate and pad to m jobs, padding the whole menu with constants if necessary. Their joint entropy B₀ is at least the sum of those m weights by the chain rule for their mutual information with the final leaf. Stop paths at the first node of mass ≤1/√L or on termination. Let E be the event of reaching that mass, and F the prefix transcript.

    Pr(E)≤C₀ B₀/D,       H(F)≤B₀(1+O(D√L)).

For the entropy bound there are at most k√L expanded nodes and unselected weights are at most B₀/m. For the probability bound take B₀≤D, the other case being immediate. At every unselected expanded node v≤w≤B₀/m and log₂(u/v)≥L/2 for large k. Thus total probability of taking any such minority edge is O(D B₀/√L). On other paths reaching the threshold at least D/2 bits of surprisal came from selected nodes or unselected majority edges. Their expected contributions are bounded by B₀ and by log₂(e) times the summed unselected minority masses, respectively. This proves the estimates. Selected here refers to the top m nodes. Extra occurrences of a chosen job cause no problem.

Extend the list greedily to k jobs by maximum conditional entropy and write X for the joint replies. Conditioning reduces entropy on average, so every job i has

    H(Y_i | X) ≤ (B−B₀)/(k−m).

Fix a reply atom x of probability p_x, write u_x=log₂(1/p_x), and predict each job by its more likely reply conditional on that atom. Let e_ix be its conditional probability of error. Put L'=L−log₂ L−3. The preceding bound gives h₂(e_ix)≤2^(u_x−L'), hence e_ix≤2^(u_x−L') and

    h₂(e_ix) ≥ e_ix (L'−u_x)_+.

Conditional on F and X, encode the remaining path by its prediction errors in order, padding to k positions by zeros. The algorithm is deterministic, so these errors suffice for decoding. There is no suffix outside E. For any λ≥0, a binary variable with one-probability a costs at most λa+log₂(1+2^(−λ)) bits by the binary entropy tangent. Take

    γ=D−2 log₂ D+C,           λ_x=γ(1−u_x/L')_+.

Average the bound, including the prefix and X. A job contributes at most one error per state, even though the event of selecting it depends on its value. Thus the expected linear charge is at most

    (γ/L') Σ_i H(Y_i | X) ≤ (γ/L') k² (B−B₀)/(k−m).

The chord bound 2^(−λ_x)≤2^(−γ)+u_x/L' gives an overhead at most

    k log₂(e) [2^(−γ) Pr(E) + B/L'].

Here H(X)≤B and we only charge positions when E occurs. Since 2^(−γ)=2^(−C) D²/L, taking the absolute constant C large enough lets the saved B₀ in the linear charge absorb the first overhead term. The other overhead, H(F) and H(X) together cost O(k B/L). Multiplying the main coefficient by L/L' and k/(k−m) adds only O(1) to γ. This proves the stated upper bound uniformly, even when B tends to zero.

## Evidence and limits

Sol inventory independently constructed a shared biased payload yielding Ω(kD/L), and derived a conditional-mode approach for high-entropy inputs. Sol entropy_tail checked the weighted stop probability and suffix accounting. [Golovin and Krause](https://arxiv.org/pdf/1003.3967) discuss information-based observation selection. The greedy step uses ordinary [submodular diminishing returns](https://thibaut.horel.org/submodularity/papers/nemhauser1978.pdf) as an upper-bound device. Here a finite total menu is charged explicitly. No priority claim or assumption of independent outcomes in the upper bound.

Python 3.13.12, seed 85, python3.13 -B verify.py. Ten synthetic trees on 48 states, five ordinary and five heavily concentrated priors. Checked selected-node entropy, greedy residuals and prediction costs. These trees were generated for identities, without optimizing their adaptive policies. Small cases use a positive illustrative threshold in place of the asymptotic L'. Seven log-domain construction scales use integer D and L, for which M=L D floor(k/D) is within LD of kL. The numerical upper expression allows a spare bit inside the positive probability bound for rounding. No huge menu was allocated. Charged 104275 units under 120000 plus unused 60000 reserve. Manifest 21a52c164a944025b956331835a609a0f7f138d7896bbac25ad70f40c8449e56. No source change, timing or model cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Where do the transitions occur as the menu ranges from barely k jobs through much more than k²?
