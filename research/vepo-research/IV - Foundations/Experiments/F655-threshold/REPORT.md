# A Delannoy law for productive verification

Saved 4a266aec0fa7c56cdc20fdff2ed739153f62ca624b816702e48a7c70f8e648c4, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7f6ca68f5f58d8c1941fe7df7201cbfab8667bf66511291b44a3e5190d68469b.

For n=2k+1 distinct additions let interior report Y_i comprise the first i−1 items of a reference list plus item i+1. Exactly the adjacent pairs conflict. Suppose at most k reports are wrong. Recover the true order by trusted prefix-set reads in r≥1 waves of unlimited width. Minimize deterministic worst total work.

**Theorem.** Work equals k plus the least b≥0 with k+1≤C_r(b), where

    C_1(b) = b+1
    C_r(b) = C_{r−1}(b) + 2 sum_{0≤j<b} C_{r−1}(j)
           = (D(r,b)+D(r−1,b))/2.

Here D(m,n) counts paths to (m,n) using north, east and northeast steps. See [Banderier and Schwer on Delannoy numbers](https://lipn.fr/~cb/Papers/delannoy2004.pdf). Summing C in b gives (1+x)^(r−1)/(1−x)^(r+1) by the recurrence. D(r,b) has generating function (1+x)^r/(1−x)^(r+1) by choosing horizontal or diagonal for each step advancing the first coordinate and interleaving vertical runs. This proves the identity.

**Reduction.** In each adjacent pair (2j−1,2j) one report must match. Consecutive matches conflict, so for a hidden threshold t in 0..k the odd reports match for j≤t and the even reports match for j>t. Every t occurs. Starting with the reference order, swap across each matching cut. These transpositions are disjoint. At all other ranks the resulting canonical order has ordinary prefix sets. Thus against this subfamily a read gives only a threshold inequality. Still, for each actual order every mismatched rank must be read as swapping across that cut affects no matched report. Feasibility against the full model is critical to this lower bound. Exactly k reads are productive, in the sense of being mandatory. Reading any matching report costs one extra unit. Both test orientations exist at each threshold boundary.

**Capacity proof.** With one wave remaining, canonical thresholds form an interval [L,U]. At every boundary j in (L,U] both ranks are potentially mismatched and neither has been read. Reading both costs one extra per boundary. Outside, finish any outstanding known mismatches at no extra cost. Thus capacity b+1. This terminal rule differs from ordinary [ordered search in rounds](https://arxiv.org/pdf/2012.00738), as does the asymmetric work accounting.

In an earlier batch the distinct interior boundaries cut the interval into cells. Each cell incurs a charge h equal to the number of matching reads. Two cells p<q have combined charge at least q−p since every separating test charges one of them. Repeated boundaries or known reads cannot improve this inequality. At most 2j+1 cells have charge ≤j, as Sol independently noted. In increasing order the charges therefore dominate 0,1,1,2,2,... . Summing remaining capacities C_{r−1}(b−h) proves the upper bound.

Attain it with 2b boundaries and consecutive child capacities C_{r−1}(0),...,C_{r−1}(b),...,C_{r−1}(0). Test the first b with even ranks and the last b with odd ranks. The charges descend from b to zero then increase to b. Truncate on the right to fit a shorter interval, dropping unused tests, which can only lower the charges. Ignore payload beyond agreement for branching. Finish by reading all outstanding possible mismatches and fill unread matches from the reports. This works on all feasible permutations.

**Consequences.** C_2(b)=(b+1)^2. At fixed r the leading coefficient in b is 2^(r−1)/r!. C_r(1)=2r, so k=2r separates r waves from r+1 for every r. Even on a path, reaching one extra read can take linearly many waves. With k=1000 the first four work optima are 2000,1031,1011,1007. These values assume unrestricted simultaneous investigations, exact ranks and the tight budget. F651 slack destroys the saving.

Python3.13.12 -B offline.py, 622084 inclusive units. Complete permutation games for k=1..3, r=1..3 and independent signed batch search allowing double tests at k=1..6, r=1..4 agreed. The small census does not establish physical independence or incidence on software histories. Next account for the width and timing of actual verification crews.
