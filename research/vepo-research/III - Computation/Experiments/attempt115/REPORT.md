# Optimal prefix attempts and their conflict with submission budgets

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same deterministic batch113 snapshot problem with cascade feedback related to [combinatorial cascading bandits](https://bkveton.com/docs/nips2015a.pdf). Count paths reached up to and including the first failed path, or all submitted paths if successful. Unknown records are independent, one per path. n distinct paths, ≤d losses and r+k calls allowed when r losses occur. This is a logical measure. Actual reads need independent measurement.

## Sharp recurrence

For k≥1 the minimax excess beyond n depends only on u paths of unknown availability. Any number of previously certified healthy paths still needing their records can be appended to each query after all unknowns until a success. This charges no extra attempts. If no query succeeds there is a spare success for remaining records. Conversely simulate known healthy inputs with dummy payloads and delete them from requests, resolving dummy-only calls locally. This cannot increase excess. When k=0 and any unresolved path remains, an all-healthy continuation is impossible to cover.

Write A(u,d,k) for this excess. It vanishes at u=0 or, for k≥1, d=0. For positive u,d,k

    A(u,d,k) = min over 1≤q≤u of
        max(q−1 + A(u−q,d−1,k), A(u−q,d,k−1)).

Indeed failure at unknown position j costs j−1 extra and leaves u−j unknowns, while success removes q. The last unknown is worst. A(u+1,d,k)≤1+A(u,d,k) by prepending the extra path to the first query. If it fails run the u-path strategy. Otherwise if the query fails later, append this newly certified path until a success. A success at once needs no further action for that path. This proves the one-step inequality, hence the failure expression is nondecreasing in j. Sol independently supplied the proof and capacity form. For fixed d,k positive the leading excess is du/(d+k−1)+O_{d,k}(1). At k=1 the excess is u−1 for u>0. For k≥2 the two branches by induction are, up to bounded errors, q+(d−1)(u−q)/(d+k−2) and d(u−q)/(d+k−2). They meet at u/(d+k−1), with bounded rounding cost.

## Exact inversion at k=2

For h≥0 the minimum u with u−A(u,d,2)≥h equals

    N_d(h)= h + sum over 1≤i≤h−2 of min(i,d).

The cases d=0 and h≤2 are immediate. Otherwise, leaving t=u−q unknowns requires q+min(t,1)≥h from the success branch and 1+t−A(t,d−1,2)≥h from failure. Thus t≥N_{d−1}(h−1)>0 and q≥h−1, with equality attainable simultaneously. Summation gives the expression. For d≥u the resulting saving relative to u excess is asymptotic to sqrt(2u). This is another short Lean target.

## Different goals

For n=11,d=11,k=2 minimum submission excess 20 forces q=5 while minimum attempt excess 6 forces q=4 (split.txt). Sol gives a smaller witness at n=10,d=2,k=2. At n=7,d=3,k=2 the unrestricted search found a joint optimum of six extra submissions and three extra attempts, improving snapshot114's attempt maximum by one.

Python 3.13.12. Run python3.13 -B on pattern.py, test.py, replay.py and split.py. The exploratory first pattern output preceded the final capacity table addition. Two identical completed verification runs. The full game through n=8 branches over every interleaving of unresolved known and unknown records, all possible first failures and all compatible Pareto choices. 170744 branches and 48780 combinations per run. Scalar optima agreed in every state tested from fresh inputs. 103423 schedule replays per pass through n=10 attained the attempt optimum. Integer inversion checked through n=110 and d=32. The first replay returned singleton queries after the final allowed failure even without enough successes left. It failed the budget check. The corrected base-case action submits all remaining records for d=0, preserving the DP value. Failed evidence retained. Next compress the joint strategy and check it on the actual Vepo snapshot fixture.
Evidence manifest SHA-256 410315c820a20846834800e1f79851cae323c9d0517d7ba5b3e035acd81395fe.
