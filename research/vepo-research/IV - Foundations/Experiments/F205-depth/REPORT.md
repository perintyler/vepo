# A strict deterministic price for every fixed number of batches

Recover a permutation matrix by deterministic cell queries with at most R nonempty batches. Let Q be worst cost, E=Q−binom(n,2). Then

    (n−1)/2 ≤ (5^R−1)(floor(sqrt(2E))+1).

In particular for fixed R the leading fraction of the board needed is at least 1/2+1/(8(5^R−1)²) in the limit inferior. Achieving additive O(n) over the serial optimum needs Ω(log n) feedback batches. F204 has O(n²/R+n) excess for 3≤R≤n. The dependence on R remains open.

## An alternative branch built from the final permutation

Remove repeated questions. Within each batch choose a fixed order and answer zero whenever some consistent matching excludes that cell. Thus after each answer the possible permutations are precisely those avoiding the zeros so far. Any affirmative answer was implied already. Exactness gives a unique perfect matching at the end. Name rows by this matching and give each matched column the same name. Orient every other cell never answered zero from its row to its column's name. There is no directed cycle, since cycling the matched partners would give an alternative permutation. Use a topological order 1 through n. Every cell (i,j) below the diagonal, i>j, was queried. This recovers the serial lower bound in [Mande, Sanyal and Zamaraev](https://arxiv.org/abs/2507.03151).

Now fix a batch t and take h newly asked below-diagonal cells (i,j) whose 2h indices are distinct and whose reverses were never asked earlier. Swap those h pairs in the final permutation. This avoids all previous zeros, hence also satisfies every earlier affirmative answer. The algorithm asks the identical batch t. Fix just the h new hits (i,j), leaving the other n−h rows and columns free subject to previous zeros. A completion exists by the swaps.

Continue answering zero whenever feasible on this restricted family starting with the whole batch t. On the free square prior affirmative constraints were implied by zeros and the fixed assignments. So at termination at least binom(n−h,2) distinct positions of this square have been asked, counting all batches. Separately, every question through batch t incident to any of the h fixed rows or h fixed columns is paid for on this branch. If their individual row and column query counts through t sum to S, the union has size at least S−h². Hence

    E ≥ S−hn−h(h−1)/2.

This applies to each chosen swap family separately. It does not require that arbitrary transcripts pay the serial lower bound. For example at n=3 two diagonal affirmative answers suffice. This invalidates the proposed uniform-transcript charging argument of Sol depth_limit. The adversarial continuation on the smaller square repairs that specific issue.

## Counting backwards

Let L=floor(sqrt(2E))+1 and let K_t count below-diagonal cells still unread after t batches of the original zero-first path. Thus K_R=0, K_0=binom(n,2). At most E newly queried cells in a batch can have a reverse already asked, by counting all above-diagonal questions on the path. Also E≤n² since a strategy can be considered without repetitions, so E≤Ln. For a strategy originally using repetitions prove the bound for the reduced cost then use monotonicity.

Among the other new below-diagonal cells call a cell heavy if its row and column query counts through t sum to at least n+L. There cannot be L heavy cells with distinct 2L indices by the displayed inequality, since L(L+1)/2>E. The endpoints of a maximal matching cover all heavy cells. There are fewer than 2L such indices and each touches at most n−1 below-diagonal cells. This costs at most 2Ln.

Write a_i and b_j for residual below-diagonal counts in row i and column j after batch t. For a nonheavy new cell,

    n+L > (i−1−a_i)+(n−j−b_j),

so i−j≤L+a_i+b_j. Those within L of the diagonal number at most Ln. Each remaining cell satisfies i−j≤L+2a_i or i−j≤L+2b_j. These two strips outside distance L contain at most 2 sum a_i + 2 sum b_j = 4K_t cells. Adding the missed reverses and heavy cells gives K_(t−1) ≤ 5K_t+4Ln. Iterate to obtain the theorem.

## Scope and checks

This is a bounded-feedback extension of the unique matching adversary. It is weaker than F203 at two batches but avoids regularity and applies to all R. No novelty priority claimed. The result concerns exact deterministic recovery under trusted permutation margins, without a distributional or randomized conclusion.

Run python3.13 -B check.py. For n=2 through 4 enumerate first question sets compatible with the identity under the zero adversary (every permutation avoiding first off-diagonal probes must contain any queried diagonal hits). For all tested disjoint directed off-diagonal choices fix those assignments, group possible permutations by first replies, and solve the optimal remaining fixed batch by recursively hitting all pairwise differences. Check the incident union plus residual bound. This actually tests unrestricted first-batch swaps in either orientation. Separately enumerate all three-wave assignments of the lower triangle at n=4,5 and check the counting inequality using just the strongest swap certificate. 313774 guarded states, schedules, sets and branches, excluding local set operations. Inference unknown.

Saved cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 27317209889aaa0c7d686d63f22f124c0550d6eadab47969f0e26b419a1ebc44.

Next test whether the row and column deficit argument can be inverted constructively. Can the allowed queries double the number of simultaneously searched blocks at each feedback boundary?
