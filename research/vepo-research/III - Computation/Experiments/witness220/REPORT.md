# Accelerate rows with several paid witnesses

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same hidden scanner as owner219. An upper bound on worst expected competitive ratio is

    (80841889 / 300000000) N + O(√N).

This improves the leading coefficient from .273869 to .269473 rounded up. The lower remains .25. Related [adaptive active learning](https://arxiv.org/pdf/1003.3967) chooses queries conditional on past disclosures. Here the number of distinct sources of a disclosure controls the rate of checking a potentially incorrect assignment.

## Policy

Keep the pilot, recovery and high-impact rule of owner219. In the two-pilot-template branch use independent continuous uniform priorities instead of normalized ranks. Process the finite ordered events below, with ties resolved by closure. Ignore pilot proofs for tentative assignment until their own priority, except that seeing C anywhere starts three-template recovery immediately. Replay already purchased information at the proper priority without paying again. Let c=.4834 and g=.6777.

At progress x in [0,1], inspect all priorities through x, pay the unassigned and check assigned rows for hypothetical impact as in owner219. Force every priority through cx. Also force rows through gx if two distinct paid rows have disclosed their fork assignment by then. Recheck this last rule on new disclosures, counting only witnesses already reached in the tentative scan. Changes need consideration only at priority, priority divided by c or g, or new evidence. Stop tentative work on the same small-residual or failure conditions. Finish or proceed in ordinary priority order, switching immediately to known-three recovery if C appears. As before, service needs actual full proof. Conditional on any pilot, an external witness of a row is another row whose actual acquired leaf keys would directly assign it at the A/B first fork using public bytes. This set is fixed, even for a C row that never reaches the putative fork. An inconsistent disclosure can trigger recovery right away, treated the same as an early stop. All priorities below refer to the initial independent draw.

## Two owners

For a target other than an optimal row let a be its fixed fork owner's priority and b the other optimal priority. Put M=max(a,b). Except for O(√N) rows as in owner219, direct assignment happens by a and the two-template branch finishes by M. Exclude separate trial and high-impact probes throughout. For a single external witness the cutoff max(a,cM) gives leading ratio at most

    1/4 + c²/12.

With another fixed external witness w the normal payment cutoff is at most

    max(min(a,w/c),gM).

Indeed by w/c the basic forced prefix supplies w if scanning that far. Priorities of nonowner targets are independent of these cutoffs. Compared with max(a,gM) the saving in expected priority conditional on a,b for an independent w is c(a²−g²M²)₊/2 by integrating the uniform w. The other possible case is w=b, giving a saving only when a>b. Integrate on the two triangles of the unit square and divide by two. The resulting coefficients are respectively

    1/4 + g²/12 − c(2−3g²+g³)/24,
    1/4 + g²/12 − c(1−g²)/12.

## Three owners

Two actual templates finish by the last owner, with the three-owner residual allowance of owner219. With a hidden third template C, let d be the C owner's priority. Actual C rows have negligible expected population on this pilot branch by direct218. For A/B targets with a non-C fork owner the max of all three owner priorities covers normal charges except accelerated forcing. For an extra payment beyond that maximum at target priority y we need y≤g, both A/B owners below y, and cy/g≤d<y. Otherwise C has already been forced by the time this payment can occur. Integrating y²(y−cy/g) to g and dividing by three gives coefficient at most

    1/4 + (g−c)g³/12.

For a C-owned fork target of priority x the known-three restart needs only priorities d and one other fixed owner e, as in owner219. Exclude optimal targets. Condition on e<x. Count n external witnesses of the C owner below x, excluding the target. Conditional on their identities, their priorities divided by x are independent uniforms even if e is one of them. This conditioning handles Sol's objection to treating e as independent of discovery. The C owner's priority is independent of these events.

When d<x, tentative work stops before reaching x in any of the following circumstances, up to null ties. If it already stopped earlier that suffices. Otherwise d≤cx forces the owner. If cx<d≤gx and two witnesses are in the forced prefix cx, accelerated payment suffices. Finally if cx<d<x precedes all n witnesses it must be paid at its own priority since the tentative policy never skips without direct evidence. The target itself cannot testify before x. No witness can be paid early and used before its priority by this policy. Earlier recovery before seeing C pays through at most d. Thus in these cases no ordinary payment for this target is needed. Conditional on d<x, these disjoint events have total probability

    c + B(n),    B(n)=(1−c)^(n+1)/(n+1) + (g−c) Pr[Bin(n,c)≥2].

The first term of B integrates the event that d precedes all witnesses on the remaining interval. Minimize over n=0..4 and use the binomial term alone at 5 for all larger n by monotonicity. The smallest bonus is .09135913274 at two witnesses. Unconditioning gives a probability of avoiding the ordinary payment of at least x²(c+min B), hence coefficient at most

    1/3 − (c+min B)/9.

All five coefficients are bounded by the stated constant. The argument bounds individual target charges even for arbitrary overlaps among fixed witness sets. Inference never substitutes for actual final proof.

## Checks

Python 3.13.12, test.py all followed by tight.py all and verify.py all. The initial search used the weaker non-C bound 1/3−c/(12g). Restricting accelerated excess to y≤g improved it. 61462 and 87592 grid points, then exact rational inequalities and 2617757 finite grid cases for both witness correlations and forced discovery. No continuous optimality claim or runtime measurements. The conditional witness order identity is a finite Lean target. Next sharpen the two-witness bottleneck by learning from the first arrival and exploiting skipped rows' predicted data.
Evidence manifest SHA-256 f7eea5294362f445f9923ca7267a169a132759a5d8af33dd3b2cb87ba5c9420c.
