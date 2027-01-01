# Exact cost of recovering a contrast space from small packages

Fix a finite set S of jobs, counter reporter sets R_c and allowed nonempty packages P⊆S costing |P|. For arbitrary row labels a_ic, v(P) is the dimension of all within-package same-counter differences. Assume some counter has two reporters. Compare v(S)>0 with the maximum density v(P)/|P|. Allow arbitrarily many copies of a counter with unchanged reporters and arbitrary labels in an unrestricted common vector space. The **supremum ratio** equals the following minimum L, taking zero density at positive total value as infinite ratio.

For each partition π of R_c, set b_π(P)=max(0, number of parts meeting P minus one). Ignore counters with fewer than two reporters.

    minimize Σ_P |P| x_P
    subject to x≥0 and Σ_P b_π(P)x_P ≥ |π|−1 for all c,π.

Thus F78's integral witness cost can be replaced in the density proof by this generally smaller price. Apply the bound after quotienting out the already accumulated space so that the comparison uses remaining rank gains.

## Proof

Order the counters. For each counter project its labels modulo the global span of earlier differences. Its resulting affine dimension d_c is the increment in global rank. Append a last coordinate one to each projected label, so the augmented rank is d_c+1. Take an ordered basis from those rows, and color each reporter by the smallest prefix of the basis spanning its row. Every color occurs and any transversal of distinct colors is independent, by the last nonzero coordinate in this basis. This partition π_c satisfies |π_c|−1=d_c. Its b_π(P) lower bounds the projected affine rank inside P. Projecting by the earlier differences inside P alone can only increase that rank. Summing gives

    Σ_c b_{π_c}(P) ≤ v(P),       Σ_c (|π_c|−1) = v(S).

The constraints imply v(S)≤Σ x_P v(P)≤L max_P v(P)/|P| at optimum. Even without copying, replacing each counter with independent unit-vector labels for its colors in a separate coordinate block preserves the numerator and can only decrease the denominator. Hence the single-copy optimum is exactly a finite choice of one partition per counter.

For the reverse bound, LP dual variables w_{cπ}≥0 maximize Σ w_{cπ}(|π|−1) subject to Σ w_{cπ}b_π(P)≤|P|. Clear denominators of a rational optimum and use these integer multiplicities of counters colored by π, each on its own independent coordinates. This realizes the lower bound. If constraints are infeasible, some nontrivial partition has zero contribution from every package, since otherwise all constraints can be met by scaling. A single such counter gives infinite ratio. These arguments work over any field.

## Computing separation

For fixed nonnegative rational package weights x and one reporter set R, put h(T)=Σ_{P meeting T} x_P. The partition condition is that the minimum of Σ_{C∈π}(h(C)−1) equals h(R)−1. This is the [Dilworth truncation used in information clustering](https://arxiv.org/pdf/1605.01233), here on a weighted coverage function at parameter one. Equivalently take independent random variables indexed by packages, shared among the reporters in each package, with entropies proportional to x. The partition test measures multivariate mutual information for that auxiliary source.

For a direct separation algorithm order the reporters. At reporter i set z_i equal to the minimum of h(T∪{i})−1−z(T) over T among earlier reporters, where z(T) sums z over T. All nonempty subsets satisfy z(U)≤h(U)−1 and each reporter belongs to a tight set. Intersecting tight sets have tight union by submodularity. Merge until the remaining maximal sets partition R, attaining the lower bound z(R) for every partition cost. Each minimization is a [maximum closure cut](https://publications.polymtl.ca/6083/1/EP-R-75-60_Picard.pdf) with reporter rewards z_j, package penalties x_P, forced i and implications from reporters to packages they meet. Thus separation takes polynomially many ordinary cuts for an explicit package list. The relation to entropy is structural. No priority claim about partition minimization.

## Sharp distinctions

Use every pair and triple package on four jobs. Counters each have exactly two reporters, given by graph edges. On the path 12,23,34 the LP price is five, by covering with 123 and 34 and dual weights 2,1,2. With one copy of each counter the maximum ratio is 9/2. If all three directions are independent a consecutive triple gives density 2/3, achieved as the maximum. Rank at most two gives ratio at most four using any informative pair. On the complete graph, half of each triple costs six and the dual assigns one to each edge. An integral support costs eight, since two triples miss a pair, a triple plus two pairs also misses an edge, and four pairs do not suffice. Two triples and their missing pair attain eight.

Sol partition_price independently obtained the flag proof and dual, plus a single-counter replication gap of four versus five for a restricted package list (review.md).

## Evidence

Python 3.13.12, seed 79, python3.13 -B verify.py. Checked primal and dual witnesses, enumerated integral covers and every assignment of three binary vectors of length three on the path. Verified the flag bounds on all subsets of 80 generated binary examples. Compared the incremental partition minimum with explicit partition enumeration on 108 weighted cases through seven reporters. The subset subproblem was enumerated, without a flow library. Charged 48244 structural units under 120000 plus unused 60000 reserve. Manifest 298c0486cb42b7e593f58c822f513824c8ab7b92819999686e3cdae0e62e27d8. No timing, source change or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Does the same partition price control the entropy of correlated nonlinear evidence?
