# Drop entire jobs under an exact future undo contract

History(jobs, atoms) takes a fixed total order of unique immutable atoms.
An atom has a birth job b or belongs to the base, then at most one
later death job d or none. None denotes a missing endpoint. A mask
enables a subset of jobs. An atom is visible if born and not killed.
Deleting an absent atom is harmless. Compare the ordered visible IDs.
This suffices for further deterministic observations of that sequence,
including bytes when contents are fixed. It does not preserve raw Git
patch applicability, guards, intermediate images, log inspection or
unrestricted operations on invisible atoms. The total order is reserved.
For comparison, [Logoot-Undo](https://doi.org/10.1109/TPDS.2009.173)
supports replicated editing with visibility metadata. Here we optimize
whole-job retention for a specified future observation family.

Let K be the retained jobs. Compare all jobs minus S with K minus S
for each permitted rollback mask S, always including empty rollback.
Sets in the permission list can represent coordinated rollback. For
independent undo of jobs in U supply their singleton masks.

## Least retention and greatest future family

At the tip every creator of a surviving atom is mandatory. Every
death of a base atom is mandatory. And for each atom with both endpoints
there is the implication

    b retained implies d retained.

These are exact, by inspecting visibility independently for each ID.
Call the least forward closure of those forced jobs the core.
For an omitted creator b the only possible new difference after undo
is resurrection in the full history. This happens exactly if d is
undone and b is not. Thus for a given K preserving the tip, its safe
undo masks are precisely the ideals of the precedence constraints

    d undone implies b undone whenever b was omitted.

policy gives those direct obligations. repair closes a proposed mask
to the unique least safe superset. Every retained birth agrees between
the histories because its death, if any, is retained. A base atom
agrees by the mandatory rule. This proves both directions.

Dually, retain adds a forced birth for each b outside a requested S
whose death belongs to S, then closes forward. For any tip-preserving
K this least plan lies inside K iff the requested family is contained
in K's safe masks. This is an inclusion-preserving adjunction. In
particular, all unions and intersections of individually safe masks
are safe. One temporary atom with endpoints b,d allows dropping both
jobs. Rolling back d alone then fails, while rolling back both works.
A dropped job can be independently reversible if undoing it can never
change the visible image. This model charges for jobs, not for the
ability to acknowledge their names.

## Buy an undo policy

The least plan for a union of offers is the union of their least plans.
Nonnegative storage cost therefore gives a submodular coverage function
of granted offers, with a fixed baseline. Two offers too expensive in
isolation can be profitable together.

optimize takes nonnegative integer job costs and (mask, reward) pairs.
Maximize total granted reward minus retained cost. Remove the mandatory
core. Each positive offer points to its additionally forced creators.
Each creator points to all required killers. Apply
[Picard's maximum closure](https://doi.org/10.1287/mnsc.22.11.1268)
with source arcs for rewards, sink arcs for costs and implication
capacities greater than all finite weights combined. A minimum cut
violates no implication. Its capacity counts forgone rewards plus paid
costs on the residual problem. After shortest augmentations the source
reachable set is itself a minimum source side and is contained in
every minimum source side, since no residual arc can leave one.
This selects the smallest optimal retained set. Report every supported
offer including zero-reward ones.

In contrast a hard budget is NP-complete. Given a simple graph create
one birth job per vertex issuing one atom per incident edge. An edge
job kills its two endpoint atoms and one private base atom, forcing
all edge jobs. Charge one per job and offer singleton undo of each edge
for one reward. With budget edge count plus k, obtaining at least
k choose two rewards is equivalent to a k-clique for k at least two.
The additional retention consists exactly of the endpoints required
by the selected edge undos, plus any optional vertices. A candidate
retention and offers can be checked directly.

Building the core and closing a fixed mask use linear graph work.
For multiple masks charge also their touched incoming edges. The
prototype uses an elementary breadth-first augmenting flow solver.
Its purpose is an exact small optimizer. It does not price the reserved
order or guarantee savings relative to residualizing individual atoms.

## Algebra 117 evidence

Sat Dec 19 17:57:18 UTC 2026 Git d6036f206787580a4b0f6d8548b43e1579589ecf.
CLI MCP 2bb27f6. Parent fb5d9937af3b09d78ebcf0d1eb079c2783e8003bb8e9448bb364625439ebf1b4 saved fbc766967d42c382e0fa59c121455980563ee875014a6138f3901a6e9ca67f29 op 3301.
Batch digests and Slot sync verified, 272 paths audited including
269 retained. Scoped Vepo check passed fmt only with host lock
warning. 272 direct tests passed. Replay python3.13 -B -P on oracle.py
and panel.py from Slot with PYTHONPATH research/delta-algebra.
Python 3.13.12. Exact outputs matched on saved replay.

729 histories with all DAG and endpoint combinations through three jobs
and seeded samples through six. 10953 retained plans and 45075 tests
of least rollback repair, all least retention and priced optimum ties
matched enumeration. Initial oracle set key corrected before results.
Fresh Sol optundo supplied the coordinated future characterization
and validated the clique reduction. Costs unknown.

Git first-parent panel with 419 eligible file histories, 902 transitions
after the initial image. Existing line matches. Reserve new IDs before
the next surviving line using append order for ties. Verified every
source transition. 13 excluded paths. Whole hunk jobs reduced 33985 to
33650 at tip, 33654 under independent undo of up to the three most
recent hunks per file. The latter saved only 1322 out of 214858 replayed
insert/discard steps across 33 files improved. File transition jobs
dropped from 902 to 863 at tip and 874 under recent undo, saving 68
endpoint effects in that last comparison. 1072 and 748 nonempty recent
undo masks respectively matched full ID replay. Priced grants were
11332 of 11397 hunk offers and 375 of 378 file offers. Unit job costs
and two reward units for every third job starting at zero. No benefit
claim for indexing costs or raw executable patches. The small effect
reduction motivates finer compilation under the same observer.

Evidence manifest SHA-256 c82c501f00ec8952fcdf7e21d366f30060cb6b22d5d8b89704a04dc68f70fed2.
