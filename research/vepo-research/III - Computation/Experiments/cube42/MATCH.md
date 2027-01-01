# Lower bound from a uniform cube matching

Fix a power of two (K=2^kge4) independently of (d), and let (T=2^d). For a fixed tiling (mathcal P), the unconditional probability of a new class at draw (b+1) is
[
M(mathcal P)=sum_{Cinmathcal P}rac{|C|}{T}(1-|C|/T)^b.
]
For all sufficiently large (d), there is an integer (b) for which every estimator from (b) iid draws with exact terminal subcubes has failure probability greater than (1/4) on some tiling at relative tolerance (c_K T^{-2/(K+1)}d^{(K-1)/(2(K+1))}), for a constant (c_K>0). This also holds if the transcript includes the exact drawn vertices. The conditional next-draw probability given the transcript is a different estimand and equals the observed fraction of uncovered vertices.

## Construction and rounding

Let (	au=(Tsqrt d)^{-1/(K+1)}), take (b) to be the floor of (log(	au)/log(1-1/T)), and put (q_j=(1-j/T)^b) and (q=q_1). Then (q/	au=1+O(T^{-1})) and (b=O_K(Td)). For each fixed (jle K), the logarithm of (q_j/q^j) is (O_K(b/T^2)=o(1)), so (q_jsim q^j). Also (q_jle q^j) for integer (jle T), by Bernoulli's inequality before raising to (b).

Use (A=192) and (r=lceillog_2(A/q^2)ceil). An (r)-dimensional active subcube has (m=2^r) vertices with (A/q^2le m<2A/q^2). Since (r=2d/(K+1)+O_K(log d)), eventually (kle r<d). Fix the other (d-r) coordinates on the active cube. Partition each of the other parallel (r)-cubes into (K)-blocks by leaving (k) active coordinates free. The active cube has a uniform random graph matching, including the empty matching among the possibilities. Its edges are dimer classes and every unmatched vertex is a singleton. The complement guarantees maximum cardinality exactly (K).

## Opposite-side unmatched correlation

For any bipartite graph and (u,v) on opposite sides, let (mathcal M) be its matching family and (mathcal M_{-S}) mean matchings leaving all vertices of (S) unmatched. There is an injection
[
mathcal M_{-{u}}	imesmathcal M_{-{v}}
longrightarrow
mathcal M_{-{u,v}}	imesmathcal M .
]
For a pair ((P,Q)) in the domain, do nothing if (P) misses (v). Otherwise switch ownership of every edge on the component of (P	riangle Q) containing (v). This is an alternating path starting at (v) with a (P)-edge. If it reached (u), it would end with a (Q)-edge because (P) misses (u), giving even length between opposite sides. Thus switching preserves that (P) misses (u) and makes (P) miss (v). In the image, (Q) covers (v) exactly when the switch occurred, in which case the same component reverses it. Dividing the cardinality inequality by (|mathcal M|^2) proves positive unmatched correlation.

In the (r)-cube let (p) be the common unmatched probability, by vertex transitivity. For an edge (uv), adding or removing (uv) bijects matchings leaving both endpoints unmatched with matchings containing (uv). Hence (Pr(uv	ext{ is matched})=Pr(u,v	ext{ both unmatched})ge p^2). Summing the disjoint edge-inclusion events incident to a vertex gives (1-pge rp^2), so (ple r^{-1/2}). In particular the singleton count (n_1) has expectation at most (m/sqrt r).

## An isolated uncovered edge is a fair posterior bit

Form the subgraph induced by uncovered vertices in the active cube. A vertex is uncovered when it belongs to no class recorded in the transcript. Write (E) for the transcript event that this graph has a component consisting of a single edge. When (E) occurs, select such a component deterministically by its labels. Every matching consistent with the transcript has either the selected edge or two singleton endpoints. All covered vertices have fixed status, and no other uncovered vertex is adjacent to the component. Toggling this edge is an involution on the consistent matchings with no fixed point. More explicitly, for a transcript of sampled class labels the likelihood is the product of the observed class masses, counted with multiplicity, and is identical for every consistent matching. If sampled vertices are also given, the likelihood is instead (T^{-b}) for each consistent matching. Thus the two completions have equal posterior weight even after conditioning on the matching outside those two vertices. Their unconditional target values differ by
[
Delta_M=rac{2(q-q_2)}{T}gerac qT
]
for sufficiently large (d).

To bound (Pr(E)), first note that at least (m/3) actual dimers exist except with probability at most (3/sqrt r), by Markov's inequality for (n_1). For a fixed matching with (n_2ge m/3), let (N) be the count of entirely missed dimers. Then (mathbb E[Nmidmathcal P]=n_2q_2ge A/6) eventually. Distinct dimers are missed jointly with probability (q_4le q_2^2), since (1-4/Tle(1-2/T)^2). Consequently (operatorname{Var}(Nmidmathcal P)lemathbb E[Nmidmathcal P]) and (Pr(N=0midmathcal P)le 6/A). A missed dimer can fail to be an isolated edge only if some other vertex adjacent to one of its endpoints is uncovered. Each such vertex belongs to a distinct class from the dimer, so the probability both classes are missed is at most (q_3). Counting at most (m/2) dimers and (2r) neighbor vertices per dimer, the probability of any missed nonisolated dimer is at most (mrq_3le 2Arq=o(1)). It follows that (Pr(E)ge 1-6/A-o(1)).

## Relative error and minimax consequence

From the construction and the bound on (p),
[
mathbb E[M]le q_K+rac mTq_2+rac{m}{Tsqrt r}q
le q^K+rac{2A}{T}+rac{2A}{Tqsqrt r}=O_K(q^K).
]
For the last step, (Tq^{K+1}sqrt d	o1), (r) is proportional to (d), and (Tq^K	oinfty). Choose (H_K) constant so that (Pr(M>H_Kq^K)le1/8) by Markov's inequality.

Put (epsilon=q/(4H_K T q^K)). Given the transcript on (E), pair the posterior possibilities under the involution and fix the estimator's independent random seed if it uses one. A common estimate cannot lie within absolute tolerance (q/(4T)) of both target values in a pair. The unconditional probability of absolute error exceeding (q/(4T)) is therefore at least (Pr(E)/2). On (Mle H_Kq^K) this error implies relative error exceeding (epsilon). The Bayes relative-error failure probability is at least (Pr(E)/2-1/8>1/4) for large (d), so some deterministic tiling has failure probability greater than (1/4). Finally,
[
epsilon=Theta_K!left(T^{-2/(K+1)}d^{(K-1)/(2(K+1))}ight).
]

The lower bound describes the worst draw count for fixed (K) as (d) grows. The rounding and isolation estimates need separate analysis for growing (K). It proves neither an upper bound nor a separation on the identical ordered-tree family. No computational tests or builds were run. Inference usage and charged cost are unknown.
