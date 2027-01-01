# Safe reordering around a chain of checkpoints

Take distinct one-time actions with binary prerequisites and ternary rules excluding a distinguished action from being first or last in its triple. Require checkpoints t₁,…,t_h in that order, meeting every ternary rule. The checkpoints can themselves be actions. A schedule is a permutation satisfying all rules, and adjacent swaps must preserve the rules. For any hitting set one may condition on one particular relative order, in which case this theorem concerns connectivity **within** that order.

## Exact projection

Use variables X_{x,j} meaning free action x precedes t_j. Add X_{x,j} ⇒ X_{x,j+1}. Thus each assignment gives a gap g_x in 0..h, the number of earlier checkpoints. Write X_{x,0}=false and X_{x,h+1}=true. Construct graphs G_g of precedence within each gap, on the free actions.

* Ordinary precedence y before x gives y→x in all graphs and X_{x,k} ⇒ X_{y,k} at every cut k. Constraints on checkpoints alone are direct checks. A binary or ternary rule involving only one free action excludes a set of gaps for that action by direct evaluation.
* If t_j may not be first on t_j,x,y require X_{x,j} or X_{y,j}. If it may not be last require at least one negation.
* If x may not be first on x,y,t_j, then x before the checkpoint needs an earlier y. Add y→x to every G_g with g<j and X_{x,k} ⇒ X_{y,k} for k≤j.
* If x may not be last on x,y,t_j, then x after the checkpoint needs a later y. Add x→y for g≥j and X_{y,k} ⇒ X_{x,k} for k≥j.
* In each G_g forbid any action x on a directed cycle from occupying g. Every gap exclusion is the binary clause X_{x,g} or ¬X_{x,g+1}.

To justify the cycle step, for each edge u→v active within g, gap(v)≤g forces gap(u)≤g by the implications at g+1, and gap(u)≥g forces gap(v)≥g by those at g. At a boundary the trivial inequalities suffice. Thus if a directed cycle contains one action in g it lies wholly there and no order can work. Conversely the remaining induced graphs are acyclic. Topologically order each occupied gap and insert the checkpoints. Every relevant predecessor in another gap is automatically earlier by the implications (apply them at the cut just after the dependent action's gap for not-first, just before the requiring action's gap for not-last). This gives exactly the feasible schedules. All lifts of an assignment are connected by swaps within gaps.

A one-bit move changes one gap by one. Say x advances from gap j to gap j−1. It can be made first in j since a required predecessor remaining there would contradict the new assignment's implication at j. It can be last in j−1 since a required successor already there would contradict the old assignment at the same cut. These implications hold for every edge of the relevant gap graphs at that boundary. Move x to the front by legal swaps and exchange it with t_j. Relative orders of all other actions in their gaps remain legal. The reverse move follows by reversal of the path. Every legal swap projects to equality or one bit flip. Therefore components correspond exactly to those of the projected 2-CNF under single-bit flips.

This gives polynomial-time feasibility and connectivity of two schedules for arbitrary h under the hitting assumption. Two assignments must agree on nontrivial strongly connected implication classes. This suffices by the sink flip argument of F239. The transfer uses the standard [Boolean reconfiguration problem](https://users.soe.ucsc.edu/~kolaitis/bio11/papers11/siamjc09.pdf). The contribution here is the gap projection, including consequences at multiple cuts and the lifting argument. With one sign only, Sol ternary245 noted that even without checkpoints moving the next desired action left is safe for not-first constraints and prerequisites. Eligibility persists when actions are added. Reverse all schedules for the dual. Mixed signs allow the F239 obstructions.

## Scope

An isolated forbidden gap can disconnect one-variable domains. For t₁<t₂ impose that x is neither last on x,y,t₁ nor first on x,y,t₂. The middle gap would need y both earlier and later. Before both, y must precede x. After both, y must follow x. The sides are disconnected. Treating gaps as unconstrained integer values and permitting jumps would miss the obstruction.

This is distinct from peak-pit domains where restrictions cover every triple. Under that stronger coverage even the schedule count is at most exponential by the permutation VC-dimension result of Raz discussed by [Cibulka and Kynčl](https://epubs.siam.org/doi/10.1137/1.9781611973099.87) applied to inverse permutations. Here many triples can have all six orders, and the number of components in the unrestricted ternary problem remains open in this investigation.

Python 3.13 -B chain.py, seed 245. Compared direct safe swaps with projected one-step movements for 4140 mixed families with two to four free actions and two or three checkpoints, 459130 orders plus assignments. The sampled rules used one checkpoint each and ordinary free-action precedences. Every projection matched feasibility and the component partition including 57 disconnected instances. Inference unknown. Saved 9b6c3baac2e460a02d13bd9c3533d00c343451a3186ad8fd18f4517f55c51414, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest eef7eafac69a32fb4a6988b549cdd5a15aff848cde70879e56940626bb067570.

Next determine whether the apparent h choices of a gap per free action can generate superexponentially many disconnected components, or whether each extra gap choice consumes additional free actions.

