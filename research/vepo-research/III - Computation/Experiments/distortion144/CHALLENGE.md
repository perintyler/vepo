# Independent challenge of the submission lower bound

Recorded 2026-12-19T18:14:51Z. Paper inference count unknown. The bound assumes the inherited per-row limit of \(r+2\) appearances and a fixed dictionary of at most \(2^{p-s}\) ordered lists across all inputs. Every unavailable diagnostic and every healthy record is required. Conditional on a row transcript, unexposed statuses remain independent fair bits.

Let an extra appearance be any appearance that does not return a new unavailable diagnostic. There are at most two extra appearances, including both successes and redundant failures. Stop the first phase at the first extra appearance, including that appearance, or when the algorithm finishes. Let \(T\) be its appearance count and \(U\) the number of statuses still unknown when it ends. A completed row has \(U=0\).

## A short query makes the original mask close to the dictionary

Fix an input with healthy mask \(H\) for which the first phase makes an appearance of width at most \(d\). Write \(Q\) for the set of submitted positions on that appearance, counting even known positions toward the width. Change only the previously unknown bits in \(Q\) to healthy. The earlier transcript and that query stay fixed. This appearance now either succeeds or returns a known diagnostic, so it is the first extra appearance. There can be at most one later success. Let \(B\) be that success's unordered list, or the empty set if none occurs.

Outside \(Q\), the modified input agrees with the original and all healthy records must come from \(B\), since no success happened before the chosen query. Every position in \(B\) is healthy in the modified input. Consequently \(H\triangle B\subseteq Q\). This argument permits overlap on successes and arbitrary permutations of every query. It also permits a query with a known unavailable position. The modification preserves all exposed payloads and can choose any valid payloads at newly healthy positions.

Thus the event of any short appearance in the first phase has probability at most

\[
\delta_d=(2^{p-s}+1)2^{-p}\sum_{i=0}^{d}\binom pi.
\]

For each fixed \(0<\epsilon<1\), take \(d=\lfloor(1-\epsilon)s/\log_2(p/s)\rfloor\). As \(s/p\to 0\), the volume bound \(\log_2\sum_{i=0}^{d}\binom pi\le \log_2(d+1)+d\log_2(ep/d)\) gives \(\delta_d\le 2^{-(\epsilon+o(1))s}\).

## The first phase exposes almost all statuses at competitive cost

Each first-phase appearance exposes at most two fresh statuses in conditional expectation. Exposure scans distinct unknown positions up to and including the first loss, potentially stopping earlier at a known loss. Summing over appearances gives \(p-\mathbb E U\le 2\mathbb E T\).

After the first extra appearance there is only one extra appearance left. If \(u>0\) statuses are still unknown at any ensuing query, that query must submit all \(u\). On the continuation where every unknown status is healthy, the next query necessarily spends the last extra allowance, because it can produce no new unavailable diagnostic. It must therefore retrieve every unknown record. The same reasoning applies on each subsequent appearance that starts with one extra allowance and unknown statuses. Given \(U=u\), if exactly \(r'\) unknown positions are unavailable, the remaining cost is at least \(r'(r'+1)/2\). Each appearance that retrieves a new unavailable diagnostic must have submitted all positions with unknown status at that time, including all remaining unavailable positions, and can return only one new unavailable diagnostic. Before these diagnostics are exhausted the allowance cannot be spent, since then the all-healthy continuation for the remaining unknown statuses would be impossible to complete. Since \(\mathbb E[r'\mid U=u]=u/2\), the conditional mean remaining cost is at least \(u^2/8\).

Write \(C\) for the expected number of submitted positions. Any sequence competitive with the proposed scale has \(C=O(pd)=o(p^2)\). The remaining cost bound gives \(\mathbb E U\le\sqrt{8C}=o(p)\). On masks outside the short-query event the first phase costs at least \(dT\), and \(T\le p+2\) on all masks. Hence

\[
C\ge d\bigl(\mathbb E T-(p+2)\delta_d\bigr)
\ge d\left(\frac{p-\mathbb E U}{2}-(p+2)\delta_d\right).
\]

Letting \(\epsilon\) decrease to zero proves \(\liminf C/[(p/2)s/\log_2(p/s)]\ge1\). The competitive-sequence assumption suffices because a sequence violating the liminf would have bounded normalized cost along a subsequence. A matching causal construction still needs to account for its entire dictionary.

## Scope of the appearance limit

If the model caps only successes and permits arbitrary repeated diagnostics, the bound fails. Query the full list first. If it fails, retain the known unavailable position as a sentinel. Probe each still-unknown position followed by the sentinel. This reveals its availability while preserving both successes. With the mask learned, retrieve the nonempty healthy subsets in two fixed balanced blocks, spending at most two successes. The all-healthy row finishes on the first query. This uses at most \(1+p(p-1)+2\cdot 2^{\lceil p/2\rceil}\) lists and at most \(4p\) submitted positions. The dictionary fits \(2^{p-s}\) in the registered range, so the \(r+2\) total-appearance constraint is essential.
