# How much trust suffices to certify a recovered permutation?

A Boolean board has n rows and n columns. A valid input has exactly one discrepancy in every row and column. Output all positions on valid boards and reject every invalid board consistent with the specified credible evidence. Use deterministic cell queries. Write B(t)=binom(t,2), B=B(n), and n≥1.

## Exact work laws

If the only credible information concerns the total number of discrepancies, the following are worst-case optima.

| Information | Reads |
| --- | --- |
| None, or tolerance n−1 through n+1 | n² |
| At least n | n²−1 |
| Exactly n | min(n(n−1), B+n) |
| At most n | B+n |

Instead suppose a named rows and b named columns have credible upper bounds of one, with no other promises. Put r=max(0,n−a−b). The optimum is

    B+n+B(r).

If these same counts are known exactly equal to one, the optimum is unchanged when a+b<n. Otherwise the optimum is

    B+max(0,2n−a−b−1).

Thus the number of credible tests matters even if none of them currently identifies a particular cell. In particular under upper bounds a row and a column can substitute for two rows. The location of their intersection does not affect the price. Credibility must come from outside the recovery algorithm. These prices omit acquiring the evidence.

## Total information

F206 recovers the permutation under the full promise in B reads and logarithmic depth. Run it provisionally and check all inferred positives in one extra batch. Reject whenever the transcript precludes a valid permutation. On invalid inputs impose the same budget as on valid inputs. Every extendable partial transcript costs no more than a valid one and a valid extension, if it exists, agrees with the algorithm's inferred answer. Under the cap n, observing n positives in permutation position certifies everything.

For the lower bound, answer zero if any permutation remains possible. This leaves forced positives implied by the observed zeros. At a valid leaf the zeros alone must then exclude every alternative permutation. On the matched order, each unordered pair needs at least one of its crossing cells zero to exclude swapping assignments. This gives B zeros, as in [learning matchings](https://arxiv.org/abs/2507.03151). Under the cap n all positives also need inspection because deleting one is allowed. With total exactly n, moving an unseen positive to an unseen zero gives an invalid alternative. Thus either all positives or all zeros must be seen. For n≥3 the cap strategy suffices. For n=2 inspect the two diagonal entries and use the total. At n=1 no question is necessary. Sol credibility independently derived the exact total and row-only cases.

Under tolerance one, on a valid board flipping any one bit remains credible and invalidates the result. Under a lower bound n, every zero still needs inspection. Answer one whenever any permutation remains possible with that one. Then zeros are implied by previous positives under the permutation subfamily. Fewer than n−1 observed positives leave at least two permutations possible. This gives n²−1. To attain it read all but the last row, reject if those rows cannot extend and inspect every remaining entry of the last row except the required hit, forced by the lower bound. My initial prediction of n(n−1) for this case missed the cost of locating zeros and failed at size two.

## Partial margin evidence

Let x=n−a, y=n−b be the counts of untrusted rows and columns. Every cell of the x by y free rectangle must be inspected on a valid input. Flipping it preserves all credible margins. Inspect the rectangle first and reject if its hits cannot extend to a permutation. Remove all h hit rows and columns, so h≥r. The residual has side s=n−h and a known empty rectangle of size (x−h) by (y−h). Place it in the lower left. Its dimensions sum to at most s. Thus F206 starts at potential B(s)−(x−h)(y−h). Apply it and explicitly check every inferred hit. Every possible other positive is in the inspected free rectangle or incident to a credible bound already attained. Cost is at most

    xy+B(s)−(x−h)(y−h)+n−h = B+n+h(x+y−n)−B(h+1) ≤ B+n+B(r).

The final inequality follows by taking successive differences for h≥r. This upper bound has logarithmic depth. To prove optimality fix r free hits, avoid every other free cell and answer queries on the remaining square zero whenever possible under that restriction. A permutation exists by the rectangle dimensions. At least B(n−r) zeros including the given rectangle are necessary in the residual square by the swap argument. Under caps, all n−r remaining positives must be inspected. This gives equality, since all free cells are mandatory.

If r>0, the hard branch has no hits between a trusted row and trusted column. All n−r residual hits have one untrusted endpoint. Even with exact credible counts, if a residual hit is unobserved, its trusted endpoint could instead be matched to the corresponding untrusted endpoint of the first removed free hit. This preserves the exact counts but violates validity. Each such alternative requires its own new negative observation outside the residual square and outside the free rectangle. So the same lower bound holds.

## Exact margins when r=0

If h≥1 the displayed upper estimate is already at most B+n−(n−x−y)−1. If h=0 scan an untrusted row or column completely in the active square. Reject unless there is exactly one hit. Its partner has an exact credible margin because the free rectangle was empty. Thus the partner's other active entries are certified zeros. Retire both and continue until at most one untrusted endpoint remains. The last such endpoint has sum one by summing the opposite exact margins and subtracting the others. Apply F206. With u=max(0,x+y−1) full scans the cost is at most

    sum_{i=0}^{u−1}(n−i)+B(n−u)=B+u.

Every earlier free rectangle question belongs to one of these scans because no untrusted endpoint is retired as a partner and at most one is left. No repeated questions are charged. This upper bound permits linear depth for these scans.

For necessity take the zero adversary with an empty free rectangle. There are x+y distinct hits touching exactly one untrusted endpoint. Suppose k of them are unobserved. Each pair of these k needs both crossing zeros checked. For two missing hits on untrusted rows, relocating either to the other's row at the same column respects the credible margins. The transposed case is identical. For a mixed pair one cross cell is free and mandatory. The other joins the two trusted endpoints. Removing both missing hits and adding that trusted cross cell preserves all exact margins. So that second cross cell must also be inspected. These pairs cost B(k) beyond the baseline B, and x+y−k incident hits were seen. Minimize the sum to obtain B+u.

## Scope and controls

Earlier matching work considers the fully promised family. [Vector-matrix-vector tests](https://drops.dagstuhl.de/storage/00lipics/lipics-vol176-approx-random2020/LIPIcs.APPROX-RANDOM.2020.26/LIPIcs.APPROX-RANDOM.2020.26.pdf) permit aggregate measurements. These laws concern local verification and reconstruction under partial trust. No claim of absolute novelty.

Run python3.13 -B revised.py for optimal adaptive decision trees through n=3. Memoize the best split of each remaining set of credible boards. A leaf contains no valid permutations or just one board. Run law.py to compare all sizes through three and check upper budget identities through n=20. The failed check.py is retained. Counts 199+49005+10625 guarded states and algebraic cases. Inference unknown.

Saved 2e5cf1691e5722492ba25175913d698c0608424a649b5af195c7125305d4adf0, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest faa8e4ba4a22f1b89ba91048e902ba7b1866708b3f3c397597c04ae0ccec5217.

Next implement the cap certificate and investigate the work-preserving depth of exact partial margins.
