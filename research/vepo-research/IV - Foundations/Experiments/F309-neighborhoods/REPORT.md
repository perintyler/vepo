# Information cost of leaving a vertex unchecked

Saved 6339210f3831f003e4fd45d176680a014b99f4c9b89aca1a7d691f149ea69025, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest cdf3cb32c31b0e8f18f26e793a79753a9d323fd943224d0d4436a83fe10b9a14.

Fix a simple graph on n≥2 vertices. A set of active vertices fails a check if it contains an edge. Observe all but one vertex in the next run, succeeding when the answer is forced for all completions. Given iid full histories, require ε-optimal probability of success with confidence .9 over training and randomization. Write d for the VC dimension of the family of open neighborhoods. For independent full-support vertex bits, the worst-case history count among graphs of dimension at most D≥1 is

    Θ(min(D, log n) / ε²)

for sufficiently small positive ε. Dimension zero is trivial. In contrast, allowing arbitrary within-row dependence costs Θ(log n/ε²) already for matchings of even size n≥4. An individual graph with high dimension need not be hard, for example if it also has an isolated vertex.

## Independence pays for complexity

Let E_i be the event that flipping vertex i changes the answer, r_i its probability and p_i its activation probability. The failure to resolve when omitting i has probability r_i. Write T=Σp_i. When an edge exists, only endpoints of any one present edge can be pivotal. Otherwise i is pivotal exactly when it has an active neighbor. Thus

    Σ p_i r_i = E[number of active pivotal vertices] ≤ 2,

since E_i does not depend on its own input and inputs are independent. In particular r*=min r_i≤2/T. Use one pilot row. If it has ≥100/ε active vertices, return a uniform active vertex. The unconditional probability of using this branch and returning risk >ε is at most .02 by the displayed inequality. If T>200/ε then taking the other branch has probability ≤exp(−T/8). Otherwise the other branch uses a fresh h-row sample to minimize empirical pivotal probability.

Sol graph309 showed that pivot events can have unbounded VC dimension for a matching. Index edges by subsets S of m rows and activate just the right endpoints on the rows in their subset. The opposite vertices realize every pattern. Each row has positive probability even under full-support product sampling. Instead bound packing under the sampling law.

For any distribution Q let T_Q be the expected count of active vertices. For M≥2 pivot events pairwise separated in Q-disagreement by more than t, take m=ceil(4 log(2M)/t) iid rows from Q. With positive probability they separate all events and contain at most 4m T_Q active occurrences by union bound and Markov. On positive rows at most 2m vertices ever pivot. On the other rows it suffices to know the trace of the neighborhood on all active vertices. By the Sauer–Shelah trace bound (see [formal proof](https://devel.isa-afp.org/browser_info/current/AFP/Sauer_Shelah_Lemma/outline.pdf)), for d≥1

    M ≤ 2m + [e(1+4m T_Q/d)]^d,
    log M ≤ C d log(C(1+T_Q)/t).

For the latter, substitute m and absorb log(log(2M)/d) as in F307. If 2m dominates use log M≤O(log(C/t)).

Localize to events with P E_i≤a. The conditional signed-sum proof in F307 now uses the empirical T_h in the packing bound. With R the maximum empirical event probability in this subclass, it gives C sqrt(d R log(C(1+T_h)/R)/h). The perspective x log(y/x) is jointly concave, so Jensen allows replacing R,T_h by their expectations, without any independence requirement between them. Exactly as in F307, for Z_a the maximum absolute deviation on this subclass,

    E Z_a ≤ C [sqrt(a d_a/h)+d_a/h],   d_a=d log(C(1+T)/a).

Take A=max(ε,min(1,2/T)). Then T≤200/A on the range requiring analysis and r*≤A. With h≥B d/ε² the expected deviation on risks ≤min(4A,1) is O(ε/√B) since A log(C/A) is bounded. On dyadic shells (2^j A,2^(j+1) A] starting at j=2, Markov bounds the probability of any deviation ≥2^(j−1) A by a sum O(sqrt(d_A/(h A))+d_A/(h A))=O(1/√B). Clip endpoints at one. For sufficiently large B these failures and low-risk deviations >ε/2 cost at most .06 combined. Hence higher shells cannot win and regret is at most ε. This uses localized concentration as in [Bartlett et al.](https://arxiv.org/abs/math/0508275), with sample-dependent packing controlled by a certificate cost. Always d≤log₂ n.

## Lower bounds and consequences

Take a= floor(min(D,log₂ n))−2 when a≥2 and set m=2^a−1. Use the one-block graph of F305 with m candidates and 3m markers. Extend to n by adding independent false twins of one candidate, each having exactly that candidate's original neighbors and no edges to other copies. At zero candidate activation the ambiguity of each single omission is unchanged, the copies tie the original. Give all candidates including copies the F305 tiny probability δ/(10000n). Coupling still preserves the gap to any wrong label. The decoding and reference-law KL argument there gives Ω(log m/ε²) histories, and there are at most 4m distinct neighborhoods, so d≤D.

For bounded min(D,log n) use a star, dimension one. Give its n−1 leaves equal probabilities with chance 3/4 of no active leaves. The center's pivotal probability is 1/4. A leaf's is the center activation probability times c=(3/4)^((n−2)/(n−1)). Set center activation to 1/(4c)±2ε. The two cases require different omissions and have KL O(ε²) per row, proving the constant-dimensional lower bound by binary data processing.

A shattered set of size d≥1 forces degree ≥2^(d−1) at each of its vertices. Thus for maximum degree Δ the upper bound is O(log(2Δ)/ε²) for Δ≥1. Over unrestricted n this is tight for large Δ by the unpadded one-block construction with 4m≤Δ+1 maximal on its size sequence. For small Δ a single edge suffices.

Without independence take a matching of n/2 edges. With probability 1/4 draw all bits fair and independent. Otherwise choose a fair side, activating bits independently there with probability 1/2 and leaving the other side empty. In this component only, lower the activation probability of one hidden left vertex by 8ε when its side is chosen. Noise gives full support and equal contributions to every risk. In the other component the opposite vertex of the hidden edge is uniquely best by 3ε. Relative to the unperturbed reference, revealing mixture and side would cost only O(ε²) KL per row. Applying F304's decoding argument to n/2 possible labels gives the lower bound. Direct empirical minimization over n choices gives the matching upper bound.

## Checks

Python3.13 -B offline.py reproduces first.txt. All labeled graphs on two through five vertices with exact skew priors, degree bound, pivotal identities and active budget. Matching pattern control through nine rows and exact correlated-law gaps through ten vertices at ε=1/64. First pass 311106 units, reserve another within 1400000. Inference unknown. Next examine k omissions with joint interactions and whether sparsity in neighborhoods can still control the price.
