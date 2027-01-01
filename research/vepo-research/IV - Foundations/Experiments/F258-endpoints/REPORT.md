# The cost of histories that can actually pass

Use F251. There are m≥2 free actions and h≥1 ordered checkpoints. A passing schedule verifies every prefix under a fixed unknown set of pattern prohibitions, each involving at most two free actions and arbitrarily many checkpoint statuses. Given two passing schedules, ask for further passing histories forcing those endpoints to be connected under every compatible rule system. This is weaker than universal connectivity. F257 checks the endpoint claim in the strongest compatible model. We count additional positive histories. No negative reports, side observations or oracle for choosing passing schedules are assumed in the certificate.

## Optimistic designs

For action x let its movement interval be the set of checkpoints where the two endpoints put x on opposite sides. This is a contiguous interval, possibly empty. Let D be the sum of their lengths and w the maximum number covering a checkpoint. Then

    ceil(log₂ max(1,w))

additional histories suffice **if the specified histories pass**. Color intervals by increasing start, using the first available color. At most w are needed by [interval partitioning](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pearson/04GreedyAlgorithms-2x2.pdf). Give colors distinct bit strings of the indicated length. For each digit send each moving action to the left of all checkpoints if its digit XOR its initial membership at a crossed checkpoint is one and to the right otherwise. Nonmoving actions may go last.

If the endpoints are disconnected in a compatible system, the F247 projection has a nontrivial implication class changing value. It includes two distinct actions at a common checkpoint. Their membership bits agree throughout all evidence, or are opposite throughout. Both move across that checkpoint. After XOR with their initial values their columns agree. This contradicts the assigned colors.

For tightness let all w actions move from before all checkpoints to after all of them. At r<ceil(log₂ w) take h−1>rw. Some internal gap contains no action in any additional history. Two actions have identical membership columns there, including the two supplied histories. Imposing equality throughout this gap is compatible, and stops any path between the endpoints. Thus the optimistic bound is attained with sufficiently many checkpoints.

## Positive evidence constrained by feasibility

Now require every extra history to pass in a given system where the endpoints are in fact connected. A certificate of at most max(0,D−1) histories always exists. F249 gives a path flipping each differing membership bit once. Keep one schedule per interior bit assignment along it. All these assignments are feasible in every compatible model, since each is exhibited directly. Consecutive assignments are connected by the F247 lifting argument even if their within-gap orders differ.

This existence result is sharp at one checkpoint. Take m alternating movers initially on the left, right, left, right, … and finally on the other sides. Require their flips in that order. For two consecutive movers x,y where x moves right prohibit both present before the checkpoint (checkpoint cannot be last on that triple). For x moving left prohibit both absent after it (checkpoint cannot be first). The feasible flip sets are exactly prefixes. Each intermediate cut must be witnessed. Without its unique asymmetric progress on that consecutive pair, the other checkpoint constraint can be imposed too. This makes the two cut bits complementary and locks the endpoints apart.

### Every aspect ratio at arity four

The worst realizable cost is Θ(mh). For h≥2 use p=floor((m+1)/3) rows, each with two right-moving actions, plus p−1 left-moving carriers between successive rows. Start with all right movers before the chain and all carriers after, and reverse those groups at the target. A carrier may cross the last checkpoint only after both actions of its preceding row have crossed it. Both actions of the following row may cross the first checkpoint only after that carrier has crossed it. These are the same ternary rules as above. They force the rows to move sequentially.

In gaps 1,3,5,… strictly inside the chain impose a precedence on each pair, alternating its direction at successive selected gaps. Each such rule needs only the adjacent checkpoints and the two actions. These gaps are separated so there is no conflict. Move a row across the chain as a pair, one checkpoint at a time. In each unrestricted gap order its members to match the next restricted gap. Move the rightmost member across first, then the other. Swap internal order in unrestricted gaps as necessary. After each row move the connecting carrier across. This gives a legal route, with within-gap sorting at the ends.

For every row and each selected gap, some extra history must show a split of the pair at a prefix in that gap. Otherwise a compatible prohibition can require equality throughout that gap, locking the two endpoints apart. A history can witness at most one such demand. Splitting a pair in two gaps forces the same split at all intervening checkpoints, so opposite required directions at consecutive selected gaps exclude it. Two rows cannot be split in interior gaps together because of their carrier. The p floor(h/2) demands therefore need distinct histories. Spare actions can be left unrestricted. Sol cert258 suggested alternating checkpoint constraints. A mixed membership restriction cannot be applied at just one cut in this language. Spacing the gap restrictions and adding the carriers repairs this issue.

### Even ternary rules can cost quadratically

For n≥1 take h=2n−1 and m=4n−1. Use n right-moving pairs A_i,R_i, n left movers B_j and n−1 left carriers. Start and end as before. In cell (i,j), use level k=n−i+j with one-based indices. At that checkpoint require the flip order A_i, B_j, R_i for odd j and R_i, B_j, A_i for even j, with the two ternary precedences described above. The exit action in one cell is the entry action of the next, connected by nesting. Link rows via a left carrier crossing immediately in the sense of precedence after the final exit at its level and before the next row's entry at the lower level of that entry.

All displayed events form a single precedence chain. Along it A_i and R_i visit increasing levels, and B_j visits decreasing levels in successive rows. The carrier visits decreasing levels too. Hence there is no conflict with the full nesting orders. Insert omitted events along each action chain to obtain a linear extension. All rules concern checkpoint cuts only, so this realizes a legal monotone path by F247.

Every horizontal edge in this chain must have its own observed intermediate progress. Without it one may add the opposite checkpoint condition on its pair, locking the endpoints apart, exactly as for one checkpoint. No history can exhibit two such intermediate states of the chain. This forces 2n²+2(n−1) additional passing histories, even when the adversary is limited to ternary rules.

## Validation

Python 3.13 -B -P with PYTHONPATH set to the absolute saved research/foundations directory, run grid.py and rows.py. The grid test checks event orders through n=16 and uses the saved planner through n=6. All 16384 gap assignments at n=2 produced 38 feasible ones, each witnessing at most one of ten demands. The optimistic design was checked against the strongest compatible model for all unordered distinct schedules at five small sizes. The row test checked routes at p=1..3,h=2..6 and all legal orders for p=1 or p=2,h≤4 (all p=1 sizes included). Total 36078+25111 structural cases. Inference unknown. Saved 872f951abc3f1d0ab7742670e76f8fe4dd143e23585f670355db71291bad4e38, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 17138abf59562356b5b26b617518e092ab839470bee8c506bd9805e0cc5fb8e7.

Next determine the worst realizable cost as a function of both m and h when all unknown rules have arity at most three.

