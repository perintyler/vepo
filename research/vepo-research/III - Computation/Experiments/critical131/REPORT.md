# At the zero-rate boundary, fixed schedules require growing advice

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Common-order special case of advice130. There are p=4m paths. Predict a bulk request or a singleton scout on each path before learning its binary status. Some policy among L must make at most m mistakes of each direction for every word. The encoder may specify the policy. This is an adaptive covering game with separate directional limits. [Ellis, Ponomarenko and Yan](https://arxiv.org/pdf/math/0407504) and [Cooper and Ellis](https://arxiv.org/abs/0909.0029) treat adaptive covering with symmetric radii. Here an aggregate radius p/2 would admit just two complementary fixed centers. The directional budgets change this conclusion.

## Fixed bulk sets need at least (floor(√p)+1)/73 members

This holds at p≥16. Treat each policy as a fixed subset T of predicted ones. Consider all integer weights h from p/2 through p/2+floor(√p). For a given h order the sets by r_i=||T_i|−h|, closest first, indexing from one.

If for every such h some r_i≤12i, draw an interval of radius 12i about h with that witness. Select disjoint intervals greedily from largest to smallest, discarding any intersecting a selected one. Triples of the selected intervals cover all original centers. Each selected interval contains at least i distinct family members counted by their weights with multiplicity. Thus the selected i sum to at most L. Their triples cover at most 73L integer points, proving the bound.

Otherwise fix an h with r_i>12i for every i. Start with fractional bits of value h/p. Round to integral bits of total h so that the intersection with T_i changes by at most i+1 from h|T_i|/p. Here is the full rounding argument. With f fractional coordinates, preserve the total and the first min(L,f−2) intersection sums. There are fewer homogeneous constraints than unknowns, so move along a nonzero null vector up to the first boundary. Freeze integral bits and repeat. A single fractional bit is impossible with an integer sum. At the first step where T_i is dropped there are at most i+1 fractional coordinates left, proving the bound.

Write d=h−p/2, e=|T_i|−p/2. The larger of the two fractional mistake counts is

    p/4 + |d−e|/2 − de/p ≥ p/4 + r_i/4 − 1,

using d≤√p and p≥16. Since r_i>12i this exceeds p/4+i+1 even at i=1. After rounding at least one budget fails for every center. Hence this second case cannot occur for a cover. This gives at least half log₂ p minus a constant advice bits despite the vanishing rate. Sol independently obtained a weaker polynomial lower bound via weight mixing. The elementary rounding here is deterministic. The proof needs the sets fixed throughout rounding.

## Exact two-policy horizon with common-order feedback

Two policies can guarantee 3m+1 predictions. Use opposite constant predictions until one dies on its (m+1)st mistake. If the survivor has j mistakes, elapsed steps are m+1+j. It can survive 2m−j more steps by spending only remaining directional capacity. Conversely produce a 1 whenever either predicts 0, else 0. Each 0 then charges both, each 1 at least one. At the first death, if only one dies, it has m+1 misses of a 1. With b common zero mistakes and j one mistakes of the survivor, elapsed steps are at most b+m+1+j. Contradict the survivor until death, requiring at most 2m−b−j+1 more steps. A simultaneous death is already early enough by the counts before the last step. Thus at m≥2 two cannot cover. Sol gave this adversary independently.

## Finite search

Each state is the sorted list of live pairs of remaining budgets with global swap symmetry, plus remaining steps. Choose a split of policies into bulk and scout. Update both adversarial successors and drop exhausted policies. This is an exact game because every deterministic policy can simulate the joint state from common history, including a consistent permutation of identities. A single policy covers its combined remaining budget. The pair pruning test kills by charging at least one mistake per round.

Python 3.13.12. Run nice -n 15 python3.13 -B repair.py. Completed 224,435 states and 2,581,392 branch terms. For m=1 two suffice, for 2 through 4 exactly three, and for 5 through 7 exactly four. Four also suffice through ten. The first growing sweep settled m=8 for three policies negatively before stopping in the next size on a counter assertion. The second reached four-policy successes through ten before hitting the guard while trying twelve. Both are retained as test.py and try.py with transcripts. The first script checked the guard at state entry, so the triggering transition could slightly exceed it. The completed run checks before dispatch. No arbitrary-length four-policy conclusion. The next question is whether feedback gives a strict asymptotic improvement or another obstruction forces the policy family to grow.
Evidence manifest SHA-256 bcc3353d40c5845e54987e2c0055fc69326c3aabadd81a2490f08a39115b2125.
