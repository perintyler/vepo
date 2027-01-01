# A quadratic objective hidden in guarded software histories

For a Boolean quadratic F with integer coefficients, compile a trace of
6(n+2)+3 whole jobs on fresh independent paths and exactly three pinned
jobs, one per phase. Each path is created with an absence guard then
deleted with its exact typed leaf guard. The optimizer must choose labels
0,1,2 nondecreasing per path and execute jobs in stable phase order.

Every input vector x has a canonical schedule with split count
offset + 4F(x). The minimizing schedules are **exactly** the encodings
of the minimizing vectors, bijectively. With the same n and public
coefficient bound, all instances have the same simple dependency graph,
the same create and delete counts at each job, the same path count,
and the same offset. They have identical normalized final guarded
behavior on all trees. The optimal price also agrees when the minima
of F agree. This is a construction for changing phase choices under
one fixed atomic observer, with synthetic paths.

Call compiler.compile_history(n, constant, terms, width) with triples
(i,j,w) for w x_i x_j, i≤j. Diagonal terms are linear. Use encode,
price and materialize on the result. Run python3.13 -B -m unittest
test_compiler here.

## Construction

Put s_i=2x_i−1. Expand 4F as an integer constant, fields and pair
interactions. Add two spins A and B fixed positive. Couple each field
to A and put the constant on A,B. Write J_ij for the resulting pair
coefficients including zeros. This uses the standard Boolean to spin
change of variables, compare [Lucas on Ising formulations](https://arxiv.org/abs/1302.5843).
Use k=n+2 spins, q=k(k−1)/2 and a public width H strictly above all
absolute J values.

Each spin has positive and negative literals. Use the CURVATURE.md
three-pin construction per literal. Its jobs are X,Z,Y with unit chains
X→Z→Y and X→P1→Y, plus W parallel paths each for P0→Z and Z→P2.
Pins Pi have phase i. A coherent literal has phases (t,2t,1+t) for one
bit t. An external X_u→Y_v has price one except when t_u=1 and t_v=0.
Use these additional paths.

* For each spin pair i<j and literal signs σ,τ use
  H+στ J_ij copies from X of i,σ to Y of j,τ.
* Take M=4Hq+1. For each spin use M copies from X of each literal to
  Y of the opposite literal in both directions between signs. Bias each
  extra spin positive by M further copies from its positive X to P1.
* Set W=3+2H(k−1)+3M. The layers contain all X and P0, all Z and P1,
  then all Y and P2. Within the middle layer the pin may go first.

Every literal sees total extra incident weight at most W−3. If Z=1,
setting the triple to (0,0,1) saves W while incurring at most two
ordinary internal splits and W−3 external splits. Thus no minimum uses
Z=1. If Z=0 then X=0, and lowering Y to 1 from 2 strictly helps through
P1 while all incoming external split costs weakly decrease. For Z=2
the symmetric change raises X to 1. This gives coherence and fixed
internal cost W+2 per literal.

The opposite-literal paths cost M per spin plus M if the two literal
bits agree. Each incorrect anchor costs M extra. All ordinary pair
interactions together cost at most 4Hq, so every minimum has opposite
bits and correct anchors. For each spin pair exactly one sign pair
is unsplit, of multiplicity H−J_ij s_i s_j. The other three cost
3H+J_ij s_i s_j in total. Hence the offset is

    2k(W+2) + kM + 3Hq.

The four sign counts per pair are positive with row and column totals
2H independent of J. This proves the public summary claims. Expansion
has pseudo-polynomial size in coefficient magnitude. Arithmetic on counts
does not require creating the paths.

## Observation and limits

Number the paths canonically over the sorted arc copies. Every trace
checks the same set of root absences including shape, restores the
initial tree on success, and has the same atomic failure observation.
A canceled same-phase pair still needs one root check. Let P be path
count and S split count. Across separately compiled phases there are
P+S guard roots and exactly 2S net typed writes. Same-phase operations
see their predecessors during composition. Charging every original
atom, exposing intermediate trees, or charging residence across every
boundary would change the problem.

For the DISTANCE.md family, even knowing the simple graph, public counts,
pins, common optimal price and full final guarded plan, an observer
restricted to unary tie preferences can need 2^Ω(jobs^(1/3)) queries
to learn every winning phase vector. Indeed each canonical job label
depends on at most one encoded input bit. A unary preference pulls back
to an additive preference. Membership on canonical vectors recovers
the original hidden relation. Use the same base-first tie convention,
or the corresponding uniform model, for the oracle. A tie breaker
consulting private path identities could leak more information.
The lower bound is in jobs. It is not a lower bound for Vepo reading
a public trace, where matching path identifiers immediately reveals
the multiplicities.

## Evidence

For F=x and F=1−x at H=3, enumerated 524,288 legal assignments total.
Each history has 21 jobs, 54 distinct arcs and 1,868 paths. Both
canonical schedules for each were physically expanded in the in-memory
guard model. The two traces agree on counts, dependency support and
normalized partial function. Each has a different unique winner with
2,774 roots and 1,812 net writes. Its alternative uses 2,778 roots
and 1,820 net writes. Both schedules executed correctly.

A further 450 seeded objectives checked 5,054 canonical vectors and
102,560 coherent literal assignments on the smaller cases. For p=2
the 21 instances of DISTANCE.md compiled to 507 jobs and 15,120
distinct arcs each, with identical incoming and outgoing counts.
The public bound H=13,681,281 yielded 225,683,018,421,170 path copies
and offset 112,698,430,373,886. These were compressed counts only.
The test checked sampled winners, arbitrary encoded costs and additive
preference pullback. This construction is a lower-bound witness. Its
padding precludes any efficiency inference.

## Record

Sat Dec 19 19:23:04 UTC 2026 Slot 19 Vepo CLI MCP clean 2bb27f6. 7c675b704689705619d8724787c59ad99c40e5c7cfb522efdfad4dec3648ab5a to cc93d6f18f17b31b23b43a1abbaeb3dce6b7e1d58c22f313fb58e59bfa4f4b10
op 3336. Set PYTHONPATH to absolute paths of research/delta-algebra
and this experiment in order. Run python3.13 -B -P on oracle.py,
trees.py and distance_panel.py from saved Slot. All saved outputs
matched. Sol compiler_review independently checked the reduction
and emphasized visibility and cost-model limits. Cost unknown.

Guarded edit, sync, op log, immutable bytes and mode audit of 331
retained and 3 added paths. Scoped CHECK_CHANGED_FILES vepo check
ran fmt only with host lockfile advisory. Direct 345 tests passed.
No Rust behavioral tests in this gate. Next recover interaction counts
using caller-selected schedule price probes.

Evidence manifest SHA-256 f938b57928bcc8f566f57d192cd8496f2a548c4eeaf2aded6aabedeb4f96c0c0.
