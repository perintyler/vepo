# Lower bound from uniform cube matchings

Fix a power of two \(K=2^k\ge4\) independently of \(d\), and let \(T=2^d\). For a tiling \(\mathcal P\), the unconditional probability of a new class at draw \(b+1\) is
\[
M(\mathcal P)=\sum_{C\in\mathcal P}\frac{|C|}{T}(1-|C|/T)^b.
\]
For sufficiently large \(d\), there exists an integer \(b\) at which every estimator from \(b\) iid draws with exact terminal subcubes fails with probability greater than \(1/4\) on some tiling at relative tolerance \(c_K T^{-2/(K+1)}d^{(K-1)/(2(K+1))}\), for a constant \(c_K>0\). This holds even with exact drawn vertices in the transcript. The conditional next-draw probability given the transcript is a different estimand and equals the fraction of uncovered vertices.

## Construction and rounding

Let \(\tau=(T\sqrt d)^{-1/(K+1)}\), \(b=\lfloor\log(\tau)/\log(1-1/T)\rfloor\), \(q_j=(1-j/T)^b\), and \(q=q_1\). Then \(q/\tau=1+O(T^{-1})\) and \(b=O_K(Td)\). For each fixed \(j\le K\), \(\log(q_j/q^j)=O_K(b/T^2)=o(1)\), so \(q_j\sim q^j\). Bernoulli's inequality gives \(q_j\le q^j\) for integer \(j\le T\).

Use \(A=192\) and \(r=\lceil\log_2(A/q^2)\rceil\), so an \(r\)-dimensional active cube contains \(m=2^r\) vertices with \(A/q^2\le m<2A/q^2\). Since \(r=2d/(K+1)+O_K(\log d)\), eventually \(k\le r<d\). Fix the other \(d-r\) coordinates on the active cube. Partition each other parallel \(r\)-cube into \(K\)-blocks by leaving \(k\) active coordinates free. Choose a uniform random graph matching on the active cube, including the empty matching among the possibilities. Each edge is a dimer class and every unmatched vertex is a singleton. The complement guarantees maximum cardinality exactly \(K\).

## Opposite-side unmatched correlation

For any bipartite graph and \(u,v\) on opposite sides, write \(\mathcal M\) for its matching family and \(\mathcal M_{-S}\) for matchings leaving \(S\) unmatched. There is an injection
\[
\mathcal M_{-\{u\}}\times\mathcal M_{-\{v\}}
\longrightarrow
\mathcal M_{-\{u,v\}}\times\mathcal M.
\]
For a pair \((P,Q)\) in the domain, do nothing if \(P\) misses \(v\). Otherwise switch ownership of all edges on the component of \(P\triangle Q\) containing \(v\). The alternating path starts with a \(P\)-edge. If it reached \(u\), it would end with a \(Q\)-edge because \(P\) misses \(u\), giving even length between opposite sides. Thus switching preserves that \(P\) misses \(u\) and makes \(P\) miss \(v\). In the image \(Q\) covers \(v\) exactly when the switch occurred, in which case the same component reverses it. Dividing the cardinality inequality by \(|\mathcal M|^2\) proves positive unmatched correlation.

Let \(p\) be the common unmatched probability on the \(r\)-cube, by vertex transitivity. Adding or removing \(uv\) bijects matchings leaving both endpoints unmatched with matchings containing \(uv\). Thus \(\Pr(uv\text{ is matched})=\Pr(u,v\text{ both unmatched})\ge p^2\). Summing the disjoint edge-inclusion events at a vertex gives \(1-p\ge rp^2\), hence \(p\le r^{-1/2}\). The singleton count \(n_1\) has expectation at most \(m/\sqrt r\).

## Posterior ambiguity

Form the graph induced by uncovered active vertices, meaning vertices in no recorded class. Write \(E\) for the transcript event that this graph has a component consisting of a single edge. On \(E\), select one such component deterministically by labels. Every consistent matching has either that edge or two singleton endpoints. Covered vertices have fixed status, and no other uncovered vertex is adjacent to the component. Toggling the edge pairs consistent matchings. The likelihood of the sampled class labels is the product of the observed class masses, counted with multiplicity, identical across consistent matchings. If sampled vertices are also given, each consistent matching instead gives likelihood \(T^{-b}\). The two completions have equal posterior weight even given the matching outside the component, and their target values differ by \(2(q-q_2)/T\ge q/T\) eventually.

There are at least \(m/3\) actual dimers except with probability at most \(3/\sqrt r\), by Markov's inequality for \(n_1\). For a fixed matching with \(n_2\ge m/3\), let \(N\) count the entirely missed dimers. Then \(\mathbb E[N\mid\mathcal P]=n_2q_2\ge A/6\) eventually. Distinct dimers are missed jointly with probability \(q_4\le q_2^2\), since \(1-4/T\le(1-2/T)^2\). Thus \(\operatorname{Var}(N\mid\mathcal P)\le\mathbb E[N\mid\mathcal P]\) and Chebyshev's inequality gives \(\Pr(N=0\mid\mathcal P)\le6/A\). A missed dimer can fail to be isolated only if another vertex adjacent to either endpoint is uncovered. This vertex is in a separate class, so the joint miss probability is at most \(q_3\). At most \(m/2\) dimers and \(2r\) other neighbors per dimer give probability \(mrq_3\le2Arq=o(1)\) of any missed nonisolated dimer. Hence \(\Pr(E)\ge1-6/A-o(1)\).

## Relative error

The expected target obeys
\[
\mathbb E[M]\le q_K+\frac mTq_2+\frac m{T\sqrt r}q
\le q^K+\frac{2A}{T}+\frac{2A}{Tq\sqrt r}=O_K(q^K).
\]
Here \(Tq^{K+1}\sqrt d\to1\), \(r=\Theta_K(d)\), and \(Tq^K\to\infty\). Choose constant \(H_K\) with \(\Pr(M>H_Kq^K)\le1/8\) by Markov's inequality.

Set \(\epsilon=q/(4H_KTq^K)\). On \(E\), condition on the transcript and any independent estimator randomness and pair the posterior possibilities by toggling the selected edge. A common estimate can lie within absolute tolerance \(q/(4T)\) of at most one target in each pair. Thus the unconditional probability of absolute error greater than \(q/(4T)\) is at least \(\Pr(E)/2\). On \(M\le H_Kq^K\) this implies relative error greater than \(\epsilon\). The Bayes relative-error failure probability is at least \(\Pr(E)/2-1/8>1/4\) for large \(d\), so some deterministic tiling has failure probability greater than \(1/4\). Finally
\[
\epsilon=\Theta_K\!\left(T^{-2/(K+1)}d^{(K-1)/(2(K+1))}\right).
\]

The lower bound concerns the worst draw count at fixed \(K\). Growing \(K\) calls for separate control of the rounding and isolation estimates. An upper bound and comparison on the identical ordered-tree family remain outside the argument. No computational tests or builds ran. Inference usage and charged cost are unknown.
