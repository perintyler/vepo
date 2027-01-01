# Repository size need not determine validation planning cost

Use the successful input model and count-cell theorem of SHAPE.md.
Given a directory listing of occupied immediate child paths, the
minimum certificate can be found using a trie of size linear in the
guard trie, even for an arbitrarily large unrelated tree. No child
listing answer is trusted in validation.

## Reduction

Form the guard trie of exact paths I and vacant paths E, with virtual
root, size m. At each internal guard node v with d guard children,
retain any d+2 occupied immediate children outside the guard trie, or
all of them if fewer. Represent each by **one** unrelated leaf, even
if the child is a directory. Keep I. Call the result the proxy.
It is successful. If E is empty simply read I.

Run shape.minimum on the proxy. At most 2d+2 occupied children are
visited per internal node, since at most d can be guard children.
Summing gives at most 4(m−1) visits and at most 3(m−1) extra nodes
in the optimization trie. Building, sorting and processing path bytes
remain separate costs.

**Theorem.** Minimum size is unchanged. Every optimal probe set of
the count and negative point form on the proxy trie works on the
original tree with the original tree's answers.

Normalize each touched occupied side branch to at most one count at
its root. No condition is required inside it. Replacing all its
positive probes by that count preserves support to ancestors and
removes any remaining free leaves there from the enclosing cell.
Zero and negative probes in the branch are unnecessary.

No normalized optimum queries d+2 side children at v. Replace all
those probes by counts at v and its d guard children. These cuts
isolate all side contributions from the rest. Each guard child
previously in white still has zero residual if newly cut, since its
residual was part of a zero sum of nonnegative residuals. Any white
region above v stays white outside the cut. The count at v is at
least two, protects v and supplies positive evidence to strict
ancestors. This saves at least one probe.

Consequently at every truncated node of a proxy optimum at least one
retained side child is unqueried. The node lies in black. Adding back
omitted side branches can only enlarge these already positive residuals
or the exterior. Expanding a proxy leaf into an occupied subtree
preserves white cells since each queried side contribution cancels
entirely, and all previously positive answers stay positive. Thus
the probe set lifts.

Conversely map a normalized full optimum's side queries at each node
injectively to retained occupied children. With truncation there is
still an unqueried side child. Without truncation keep the queried
children. Residual colors and positive evidence are preserved, except
that a queried black ancestor g may lose its own count of at least
two. If it now needs protection, exactly one proxy leaf lies under
g and no positive strict descendant is queried or mandatory. Move
the count at g to this sole leaf. It supplies a strict witness and
removes the sole free leaf of the former cell, so the enclosing cell
gains no residual. Nested zero cuts are unchanged. Strict ancestors
retain support. This proves the reverse inequality.

## Why a hint helps

Take n≥2 distinct top-level vacancy guards. A successful snapshot
containing just one unrelated top-level file has a certificate of
size two, the total count and a count at that file. Without a listing,
every deterministic exact validator needs at least n probes on some
such input. Answer one at the virtual root and zero or absence
elsewhere. Until n probes have been used some guarded branch remains
untouched and there is also an untouched outside name. Either could
hold the sole leaf. For zero-error randomized validators choose the
outside name uniformly among M possibilities. With probability at
least 1−n/M the first n probes along that transcript miss it. Thus
some success input needs at least n(1−n/M) expected probes. This is
a separation in the spirit of [instance complexity and certificates
in decision trees](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2020.56)
for this particular infinite-branching query language. Allowing a
directory enumeration oracle changes the model.

fringe.Children maintains an intrusive child list for each occupied
directory. Call after_change after each unit presence change using
inclusive counts, or maintain list links on zero crossings in the
index's own count loop. Each crossing costs one insertion or removal.
Use fringe.bounded(inputs, empty, children, stats) and independently
call Probes.proves from SHAPE.md before trusting any guard, with
ordinary validation on a miss. The listing should enumerate distinct
immediate occupied children. Stale listings of that form may lose
optimality. The proof checker still verifies the current snapshot.

## Evidence

10,368 small plans with varied multiplicity and ordering matched
the full optimum and checked on the original snapshots. Wider and
deeper controls included 2,000 side branches and 400 extra levels.
Eight schedules of Git d6036f206787580a4b0f6d8548b43e1579589ecf
checked all child lists against complete reconstructions, certified
every phase, matched full optimal probe counts and reached the typed
target. Node counts below sum over phases.

| Schedule | Full optimization trie | Proxy trie | Children visited | Shape probes |
| --- | ---: | ---: | ---: | ---: |
| One phase | 515 | 515 | 0 | 1 |
| Four chronological | 981 | 921 | 402 | 87 |
| Four from cert4.json | 1160 | 635 | 115 | 25 |
| Each commit | 40728 | 5753 | 3156 | 310 |

For each commit separately, planning also built 3,616 guard nodes
and opened 847 child lists. The auxiliary scanned 1,626 updated
counts and made 514 list insertions and eight removals. The four
phase certificate schedule used 1,598 updated counts, 506 insertions
and no removals. Query reduction alone cannot establish a time gain.
Full replanning may still be wasteful for a single validation.

Run python3.13 -B -m unittest test_fringe from this directory.

Sat Dec 19 19:44:57 UTC 2026 parent 3fee6c5f2ebb308c724cabb448ce27c33ab3cd7572500312890376a3e5aab642 new 16a1fd25e9e4c8fc8666c33175e19f5fe879866b95bf5defbe8be9a3b7a5b6fe op 3345. Vepo clean CLI MCP 2bb27f6 sync lifted 0. Verified 346 retained, 3 additions bytes modes. Scoped vepo check passed fmt only host Cargo.lock advisory, 363 Python tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then python3.13 -B -P on oracle.py and panel.py here, both saved replay outputs matched. Independent Sol fringe_review confirmed proof and sharpened singleton shift. Costs unknown. Next exact minimax with no hints.

Evidence manifest SHA-256 9c6374ebe39252609bd78a1006ddf26f85a18ccdbee28de9eb5a76dd6412d6bf.
