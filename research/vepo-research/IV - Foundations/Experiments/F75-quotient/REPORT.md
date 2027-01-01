# What information survives beyond the purpose of a measurement?

## Theorem

Fix rational matrices A and a finite menu of linear measurement blocks on a finite-dimensional vector x. The target y=Ax lies in an arbitrary specified subset of the image. Every x with such a target is possible. A policy makes a bounded number of adaptive choices from finite actions, including batches, stopping and finite outputs. Success in [0,1] depends only on y and the action sequence. Requiring the support of a particular equation to have been measured is allowed. Exposing raw numerical replies gives exactly the same optimal worst-case success as exposing after each step just

    all values u·x for u in row(A) ∩ row(H),

where H stacks the queried blocks so far. A canonical basis suffices. This holds for deterministic and randomized strategies separately, and also over finite fields. It concerns information complexity, with no efficiency or computability bound on the strategy.

## Online construction

Write x=S y+N z in fixed linear coordinates, with S a section on the image and N a basis matrix of the d-dimensional kernel. Along a query path greedily retain each row whose restriction to the kernel is independent of previously retained restrictions. Call the retained matrix B. For any queried row h we have hN=λ BN, with unique coefficients λ. Thus h−λB lies in both row spaces. For a private initial z the reduced simulator answers h by

    λ BN z + (h−λB)·x.

The last term is available from the reduced observations. Rows retained earlier keep their values and coefficients for earlier dependent rows extend by zeros. Along the final path these are exactly the true replies for S y+N(z+t), where t solves BN t=−B S y. Such t exists by full row rank. Choose one canonically depending only on y and the path. Earlier replies are therefore consistent with that single input.

For deterministic worst-case guarantees take z=0. For randomized strategies the final compatible input may depend on the coins, so that alone would be insufficient. Instead fix the target and the strategy coins. The map z↦z+t is injective. From its result and y recover the final input and replay the full strategy. The path determines t and hence the initial z. On finite fields this is a permutation, so a uniform z simulates the strategy on a uniform fiber input independently of the strategy coins.

For any finite target list over the rationals there are only finitely many path corrections t. Pick a common grid of spacing 1/L containing them, and let D bound all |L t_i|. Sample z uniformly from the centered grid cube of radius M grid steps. By injectivity the image distribution differs from the starting distribution in total variation by at most

    min(1, 2dD/(2M+1)).

Indeed every point outside the starting boundary of thickness D maps inside the cube. No sum over paths is needed. Consequently for each listed target, averaging over strategy coins gives at least the raw strategy's worst-case guarantee less that error. The comparison uses a true input distribution independent of the strategy coins. Whole fibers are essential here.

Reduced policies are products of finite action simplices over countably many possible histories. Fresh conditional action draws reproduce any private randomized policy by conditioning on its own action and observation history, which the policy remembers. For each given target only finitely many histories are reachable and its success is continuous in those coordinates. Enumerate targets, simulate the first j to error at most 1/j and extract a coordinatewise convergent subsequence by diagonalization. The limit meets the original guarantee at every target. Conversely raw replies compute reduced ones by elimination. This proves equality. The compactness step need not yield an executable finite description.

## Consequences and limits

* After grounding known contributions, let y be the entire vector of oriented discrepancies of F71. For an incidence matrix, the obtainable linear combinations of y have coefficients constant on each component of the unread graph. Thus the reduced reply is the **signed total per component**, even with arbitrarily many violations and cancellations. The unique-defect case gives the component oracle of F73. Replacing many signed defects with one remains unjustified.
* When x=(y,z), observing just z reveals no target rows. If the promise imposes z=y with y∈{0,1}, a single raw z observation determines the answer while the reduced observation is constant. The randomized worst-case guessing probabilities are 1 and 1/2. Restrictions such as bounds or a prior conditional on the target must be evaluated separately.
* Two individually useless probes z and y+z together recover y. Immediate marginal rank can be an unsafe rule for discarding work.

The invariant averaging principle is related to [Liang and Barron, §V](https://www.stat.yale.edu/~arb4/publications_files/exact%20minimax%20strategies%20for%20predictive%20density%20estimation%20datacompression%20and%20model%20selection.pdf#page=10). The strategy formulation uses perfect recall as in [von Stengel](https://www.sciencedirect.com/science/article/abs/pii/S0899825696900500). Here the explicit online reduction identifies a changing row intersection and uses a single pathwise injection. No priority claim.

## Evidence

Sol fiber_audit independently proposed retaining independent kernel restrictions, lifting rational translations path by path and applying compactness. The injection removes the suggested union over paths. Python 3.13.12, python3.13 -B verify.py. Four targets, two nuisance dimensions, six mixed query blocks and three steps. Verified replay and injection under reply-dependent rules, and checked the induced ambiguity on all 216 three-block histories, exhaustively on binary fibers and via compensating witnesses over rationals. Binary distributions identical. Maximum observed transcript variation 30/49 and 76/225 on rational half grids with radii 3 and 7 steps respectively, with different policy counts. These finite differences provide no asymptotic rate estimate. Charged 86652 units under 115000 plus unused 65000 reserve. Manifest 4bc36ca7d5f63bb639571ba14e8fadbcd3c6455e2be184f927cd0e0b02a7403a. No source change, timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7cef53406ff0f776217b0536a50334cb9a3187412115ea9cb2deabc852658003, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can we identify exactly when individually uninformative investigations synergize, and choose useful batches before observing their values?
