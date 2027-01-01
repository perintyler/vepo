# Which population facts survive evidence reuse?

Saved 761dd9d535bb4c84ed4773cb3170eee76c740dfa0cd25bfb00f97ff1df971727, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence d54a3ede33134fb8cbe47acdd1c59de39d676ee512d93578d2cd394f6d59136f.

Each independent task chooses a latent state including x∈[−1,1] and local functions. Trial i sees independent sources in a prescribed scope plus private randomness and emits a sign with conditional expectation x given the state. Source values are independent given the state and can have arbitrary alphabets. Only one full vector per task is observed, without source values. The state mixture and maps are unknown. For bounded f, E f(x) is identified over all populations iff f is a polynomial of degree at most the maximum number ν of disjoint scopes. In particular E x² needs just one disjoint pair and can fail even with arbitrarily large fractional matching. The claim concerns exact population identification, independent of finite sampling noise.

## Proof and a stronger dimension formula

Use the overlap graph on trials. Write C(S) for the vertices incident to at least one overlap within S. The conditional product moment on S equals that on C(S) times x^{|S|−|C(S)|} by independence. These groups (k,C) with k=|S|, C=C(S) are a basis in the following sense. The linear span of attainable probability vectors has dimension exactly the number of groups including the empty subset. A score has state expectation depending only on x iff for every group with C nonempty its coefficients in the sign-product expansion sum to zero.

Indeed write the score ∑ c_S ∏_{i∈S} Y_i. Take any nonempty C equal to a union of endpoints of overlap edges. Choose edges covering precisely C. For each edge put an independent fair sign in one shared source, bundling as needed. For i in C set the local response mean given its source values to the following value

    x + t_i ∏_{e incident to i} Z_e.

Use independent private randomization to realize the signs, others with mean x, taking t_i independently small for |x|<1. Each marginal remains x. The coefficient of ∏_{i∈C} t_i in the score expectation must vanish, yielding

    ∑_{S⊇C} c_S x^{|S|−|C|}=0.

Hence at every cardinality the sum over supersets vanishes. Containment of C in S is equivalent to containment in C(S). Descending subtraction over possible cores gives the individual group constraints. Conversely these constraints suffice by factorization. The surviving score expectation is the polynomial of the empty-core groups. For it to be zero on every state also requires all their group sums zero. Since sign products form an invertible basis, this proves the dimension claim. Sol independently gave the necessity via inclusion-exclusion.

Identification implies a score representation. Every finite linear relation among pure-state probability vectors splits into positive and negative parts of equal mass. Normalizing gives observationally identical mixtures and thus identical target. The target defines a linear functional on the span and extends to the full finite space. This proves necessity even for nonlinear population inference. Sufficiency follows by taking products on a matching.

## Separation

Three trials each use the two sources on their incident edges of a triangle. One population has x=0. With probability 1/4 take independent fair signs, otherwise uniformly choose two trials to copy a fair shared sign with the third independent. The other has x=±1/2 equiprobably with independent replies given x. The laws coincide at all eight outcomes, with respective target second moments 0 and 1/4. All pairs can overlap on distinct inputs even for a complete graph of m trials with fractional matching m/2. Thus the rare-event testing law of F135 and the moment law are different.

[Drton and Richardson, Lemma 4](https://arxiv.org/pdf/0707.3794) give the connected-component independence property for marginal graphs. [Hoeffding](https://www.tandfonline.com/doi/abs/10.1080/01621459.1984.10478101) recalls the polynomial criterion for multinomial sampling. Here local independent-source constructions give the converse and full linear rank with tied means. No priority claim.

Python3.13.12 -B offline.py reproduces first.txt, 127034 units per pass, 254068 with replay. Checks the cancellation matrix by binary rank on every labeled graph through four vertices and empty, complete, cycle and star through eight, plus the rational triangle. Binary full row rank implies real independence. The complete graph on eight has dimension 249 and only degree one survives, versus dimension nine and all eight degrees on the empty graph. Inference unknown. Next quantify the size of ambiguity beyond exact identifiability.
