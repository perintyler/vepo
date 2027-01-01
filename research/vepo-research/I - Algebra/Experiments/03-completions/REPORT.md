# When does the unseen history matter?

A finite family of adversarial histories decides whether a partially explored ancestry graph determines Vepo's comparison choices. Each negative answer comes with a distinguishing completion. This is an exact statement under a graph abstraction. The production cuts in cycle 02 have a cheaper check.

## Problem

Known directed acyclic graph K, child to parent. For pending vertices P no parents have yet been read. Other rows are final. Completions preserve distinct known labels and add any finite set of vertices and edges with tails pending or fresh, subject only to acyclicity. A fresh label ordered before all known labels is available. The input word of known vertices may repeat IDs. Observe its first-occurrence maximal subsequence, then the minimum sum comparison ID on this subsequence and on the full word. Distances are shortest parent distances including zero, missing distances infinite. Ties favor smaller labels. A list of length below two or an empty common set gives None. The empty completion is allowed. No interpretation of unknown hashes as freely forgeable actual Vepo objects is intended.

For a known target v test the graph E(v) adding p→v for every pending p that v cannot reach in K. Test one extra graph pointing all pending vertices at a fresh minimal sink. The observation is fixed in every completion if and only if these |K|+1 completions agree with K. Acyclicity holds since any simple cycle with added edges would have to visit v twice or use a forbidden v-to-p path.

## Proof

For any source s and known target v, E(v) attains the shortest distance L(s,v) possible in any completion. Take the first pending vertex on a shortest path using any new edge. It is already reachable in K. Acyclicity excludes v reaching that vertex in K. Redirect directly to v. Equivalently L is the minimum of d_K(s,v) and one plus the least known distance to an eligible pending vertex. The extra sink similarly minimizes distance to any fresh target.

If a maximal input can be demoted, some other current maximal input can reach it in a completion, by extending the dominating input to a current maximum. The corresponding redirection realizes this change. Existing comparabilities persist, so no other change of maximal subsequence is possible unless a maximum is lost. Test this condition first. The remaining two lists are consequently fixed. None due to arity is fixed. None due to disconnection changes exactly when a common target becomes possible, detected by distance attainment.

Let current winner w be finite and challenge it by any known v distinct from w which is common in a completion C. Put c=d_K(v,w). In E(v), any path using new edges must pass through v and may use only one added edge. Thus

    d_E(s,w) - L(s,v) = min(d_K(s,w) - L(s,v), c)
                       >= d_C(s,w) - d_C(s,v).

Indeed C preserves old paths and allows reaching w via v whenever c is finite. Summation with repetitions preserves the advantage, including a tie decided by ID. If v can defeat w then E(v) makes w lose, though a third vertex might win. The fresh sink improves no old distance and wins any available fresh tie. Conversely each test is an allowed completion, proving necessity.

The proof yields an executable test requiring no explicit enumeration of unseen histories. With a known distance matrix, scan the eligible pending set for every candidate and source, and sum the two scores using the displayed minimum. The reference implementation uses all-source BFS in O(V(V+E)) time and O(V²) space plus O(V k (1+|P|)) evaluation for list length k. An abstention returns the extra edges. The old winner's score can change in the same completion. Holding it fixed yields only a sufficient certificate.

## Challenges, limits and experiments

Fresh gpt-6.2-sol extreme_review independently supplied the margin proof and an example with raw scores (7,∞) becoming (5,6). Its raw comparison is fixed, but its heads can change by one extra edge. The first run preserved that caveat. In strength.py, a search varying four path lengths and multiplicity over 1..6 found no strict separation in a two-head template. Using three distinct heads and four lengths in 1..6 gives a smallest member with 16 vertices for that second template, without a global minimality claim. In strength2.txt the lists are adjacency rows indexed from zero. Inputs [2,3,4] all reach pending 5. Target 1 reaches incumbent 0. Initially their scores in ID order (0,1,5) are (7,∞,7). Adding 5→1 changes these to (5,6,7). The stale-score test abstains. Checking every fan certifies the full observation, including heads.

Python 3.13.12, deterministic. Run `python3.13 -B certain.py` and `python3.13 -B strength.py` in this directory. All labeled DAGs on 1–3 known vertices, each pending subset of sinks, words of lengths 1–3, all consistent labeled DAG completions with one more vertex ranked first. Of 3,004 partial query cases, 2,272 certified and 732 distinguished. The independent exhaustive side compared 105,334 completion pairs. Zero disagreements. Every returned witness changed the observation on replay. The stale bound matched at this size. This enumeration includes known vertices outside the inputs' reachable subgraph. The unbounded result follows from the proof.

A boundary of the abstraction matters. Let two sources each have a disjoint direct pending parent and a separate two-edge path to the same known sink w. New shortcuts into the sources can change the maxima. If instead observing only the raw comparison with a restriction that pending rows may only point to fresh nodes, a new common sink ties w at 4. With w already the least possible ID this cannot displace w, whereas a fresh smaller ID would. Restricted admissibility or actual content-addressed labels can therefore make the adversarial family conservative. Likewise, changing a comparison ID need not change projected bytes. Never infer a public conflict solely from a graph witness.

This is a certain-answer question in the sense of [Libkin](https://ijcai.org/proceedings/2015/609). [Barceló, Libkin and Reutter](https://pbarcelo.ing.uc.cl/jacmblr.pdf) study graph patterns with variables and regular path constraints. Our unknowns are whole outgoing parent rows and our observable is a ranked aggregate with potential common-ancestor changes. The extremal margin proof is the contribution relative to those methods. No absolute novelty claim.

Control `01265e564a515bf4aee5fb4261121c13ecd6cc7b97a7dc746f734ad851249142`, production cut candidate `7d3b6ebb21d40bc9883bd0eab410047577f7cd05b95dadff65c9b33925df5b8b`, base d6036f206787580a4b0f6d8548b43e1579589ecf. This external proof and oracle do not change those revisions. Reviewer used pure reasoning. Inference costs unknown. Next ask whether the exact test can be evaluated incrementally with linear storage and a bounded number of extra edge scans, and whether doing so beats the cheap cuts.
