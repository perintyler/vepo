# The volume of a half ball prices verification feedback

Saved aee01e23cc4f4185048baba833464a390fd3922121ea673d6136a797e5257d81, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7a0f6b21944444ecbf8a36da00ca551511fda0ed1ebcba496519af90439a7bf9.

On positions 1 through n a conflict is some marked A_i and marked B_j with i≥j. Allow all positive assignments. Promise all negatives are maximal, with A marked through k and B above k for k in 0..n. A deterministic reader has r≥1 fixed batches with feedback between them, n+c single-bit reads, integer c≥0. This suffices exactly when

    n+1 ≤ S_r(c) = |{(x,t) in Z^(r−1) × N_0 : ||x||_1 + t ≤ c}|
                  = sum_i 2^i binom(r−1,i) binom(c+1,i+1).

In particular two waves support (c+1)^2 cuts. F533 with all safe states permitted supports only 3c+1 cuts at that deadline. At fixed r the leading term is 2^(r−1)c^r/r!. [Brânzei, Paparas and Recker](https://arxiv.org/pdf/2012.00738) study ordered search with location and direction feedback. Here a cut is latent and every zero ruling out conflict must be observed. A comparison giving zero contributes directly to the certificate. Only the ones consume surplus. This explains the asymmetric metric. No claim of literature priority.

## Necessity

On each legal negative the reader must observe all n zeros, as a flip gives a conflict at that pair. This also suffices to verify safety even without trusting the promise. One batch must read the union over all cuts, hence S1(c)=c+1.

With more time, first queries partition cuts into consecutive blocks, with one boundary per distinct queried index. Within a block of m cuts no internal index was queried. Let w count first reads returning one. Fix all exterior pairs to their common values on this block. They cause no interaction with internal conflicts and on every compatible negative all exterior zeros still cost one each. Erasing the exterior reads from a simulation leaves budget (m−1)+(c−w) for the internal m−1 pairs. This bound applies even to the batch first becoming inconsistent, since at dispatch a compatible negative paid for that entire batch. Stop on inconsistency. Thus m≤S_{r−1}(c−w).

Sol supplied a particularly direct bound. For any two block ranks x,y their separation is ≤w_x+w_y since every intervening boundary charges a one to at least one of them. Therefore at most 2j+1 blocks have w≤j. Sorting by waste, the best possible capacity sum is bounded by taking costs 0,1,1,2,2,...,c,c. This gives S_{r−1}(c)+2 sum_{j<c} S_{r−1}(j), precisely the half-ball sliced along one signed coordinate. Dual purchases cannot evade the bound.

## Construction

Assign the first n+1 lexicographic points to the cuts. At each signed coordinate query the boundaries between the consecutive remaining groups. At boundary i between cuts i−1 and i read B_i if the right group has coordinate ≤0 and A_i otherwise. On a consistent negative the number of ones is at most the absolute coordinate. Continue in the uniquely consistent group or declare incompatibility if none. The final fiber has at most remaining surplus plus one cuts. Read the union of all outstanding cut zeros, costing at most n plus the span of this fiber less the zeros already acquired. Total through this batch fits n+c. Accept safety only when consistent with a surviving cut. The bound holds on positives by the same compatible-prefix argument. Counting i nonzero signed coordinates and distributing remaining slack proves the formula.

The decision after incompatibility relies on the negative promise. Without it, emit unknown or fall back to complete verification. A reported safe result is still certified. Python3.13.12 -B offline.py enumerates all first batch shapes recursively including dual purchases n≤7 and all promised bit strings n≤5, r≤4. 1306768 inclusive units. Inference unknown. Next allow deletions from negative cuts.
