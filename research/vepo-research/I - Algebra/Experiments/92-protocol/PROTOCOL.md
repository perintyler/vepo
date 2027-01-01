# Exact communication of equality for a family of private layouts

Assume m≥2 deterministic honest participants, independent arbitrary
input storage over q≥2 tokens, public Boolean concatenation schemas,
and comparison of the whole word on all masks. Each participant knows
its own stored tokens. No hidden state, effects or private randomness.
The aim is a public decision. This is a communication cost model,
with no confidentiality or adversarial integrity guarantee.

## Reduction

If the public length functions differ, reject without communication.
Otherwise consider the disjoint union of private slots. Equate slots
used at the same coordinate and mask across participants, and take
the equivalence closure. Let c be its number of components. Every
component meets every participant, since each slot is visible on some
mask. Equality is exactly constancy per component. Order the components
publicly. Each participant's local input determines a vector of c tokens,
or invalid if one component is inconsistent locally. Every vector is
possible, independently across participants. Invalid is possible exactly
when local storage n_i exceeds c. Thus the entire question reduces
to agreement on K=q^c labels, excluding any invalid response.

If a greatest lower schema exists, its slots are precisely these
components by CONSENSUS.md. Pull back the new data by the precomputed
copy maps. Otherwise compare along a star of pairs, using a complete
assignment basis from FLAT.md per edge and the interval quotient in
ORBIT.md over all selected constraints at once. The star suffices by
transitivity. The public planner fails on exact resource overflow
rather than certifying a partial computation. The fallback can be
expensive, in particular it computes a component label per input token
when sending data. The shape construction itself does not expand
individual slots. If c=0 and lengths agree, all storage is empty,
so accept for free.

## Simultaneous messages

A referee sees one message per participant, chosen without seeing the
others. For participant i the exact number of messages needed is

    K + [n_i > c].

Indeed, two distinct valid labels give different answers by fixing
all other participants to the first label. The same distinguishes
each valid label from invalid. Sending the reduced input suffices.
Ceiling logarithms give optimal individual fixed widths. In particular
for bytes each participant sends 8c bits plus one bit if it can be
invalid. Counts assume individual widths known publicly.

## Shared board

Now every bit is broadcast once. The next writer and final decision
are functions only of the transcript. Worst-case optimal cost for K≥2
is

    ceil(log₂(K + [all n_i > c])) + m − 1.

Choose a participant without an invalid value if available. Send
its label or invalid, then one match bit from each other participant.
Two waves suffice. To bound every interactive strategy, prune its
protocol tree to the paths of the K valid constant tuples. Their
leaves are distinct, since mixing two constant tuples with the same
transcript would force false acceptance.

Fix a retained path and its last branching node. Choose a label
from the sibling subtree. Every participant except the writer of this
branch must write later. Otherwise substitute just that participant's
input from the sibling tuple. The two paths have the same earlier
transcript, and the branch itself is unaffected. No later write can
detect the substitution. Hence the path has at least m−1 unary nodes
after its last branch. Suppressing unary nodes leaves a binary tree
with K leaves and height at most worst cost minus m−1.

The remaining case is K=2^k when everyone can be invalid. If cost
were k+m−1, the suppressed tree would be complete of depth k, so each
retained path would branch for its first k bits and subsequently only
the other m−1 participants would speak, once each. Run the all-invalid
input for k bits. Its prefix must agree with a retained path. Now
replace just the last branch writer on that valid path by its invalid
input. Its writes up through k match the all-invalid run, all other
writes match the valid path, and it never speaks again. This forces
false acceptance and proves the extra bit necessary.

## Interface

protocol compiles the public schedule. message is local. emit simulates
the byte protocol and returns the verdict, exact bit length and a
big-endian transcript padded on the left to a byte boundary. decide
reads just this public transcript. The smallest width speaks first,
ties by index, then the rest in index order. The invalid code is one
above the maximum valid label. Board mode uses one bit per reply.
All traffic counts exclude public planning inputs, delivery fan-out
and framing across different files. This is an in-memory experiment.
