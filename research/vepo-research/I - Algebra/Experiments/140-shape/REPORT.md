# Optimal certificates for validating an edit against an open tree

The executor in WORK.md visits paths separately. How many probes
really establish all guards? Consider finite prefix-free snapshots
with arbitrary typed leaves and infinitely many possible names per
directory. Require a map I of exact leaves and vacancy comparable
with each name in E. Their keys form one antichain, disjoint across
the two sets. This is the input side of an exact plan on globally
incomparable paths. New files elsewhere are allowed.

One probe returns either the typed leaf at a path (or absence) or the
count of leaves at or below it. Include a count of all leaves at the
virtual root. A certificate on a successful snapshot T is a finite
set of probes whose answers imply success on **every** valid snapshot
with those answers. A decision procedure accepting T needs such a
transcript. We minimize certificate size given T offline. Discovering
the transcript online is a different problem.

## Characterization

Every exact leaf must be read since changing only its mode preserves
every other answer. Replace each other positive typed probe by a count
of one there. If this permits a violating tree, restore the original
leaf instead of the one leaf anywhere below or at that path. This
preserves every original answer including negative descendant probes.
The path is irrelevant to the guards since it is in T outside I.
Thus the replacement is safe.

A count probe owns its subtree minus all strictly nested queried
subtrees. Unowned paths belong to the exterior. Call a counted cell
white if the count less its immediate child counts equals the number
of I leaves in the cell. Such a cell cannot hide any other leaf.
Call other cells and the exterior black. Then exactly two conditions
remain.

* Every e in E must lie in white.
* Every real strict ancestor g of E lying in black needs either an
  explicit negative leaf answer there, a positive count of at least
  two there, or a strict descendant with positive count or required
  leaf.

These suffice by prefix freedom. In particular any counted subtree
strictly below e has count zero on T. On new snapshots the checker
explicitly enforces this condition.

For necessity, a black e admits an insertion at a fresh child of e,
avoiding the finitely many queried paths. In a counted cell remove
one unrequired residual leaf from that cell to balance the count.
T has no leaf comparable with e. For an unprotected g, no positive
probe lies strictly below g. In the exterior remove any leaves below
g and insert g. In a counted cell remove all its unrequired residual
leaves and insert g. There is at least one such residual leaf. If
g itself owns the cell its count must be one. Otherwise redistribute
any remaining removed leaves at distinct fresh children of the owner
outside g, avoiding all probes and retained leaves. No positive
nested probe or required leaf is displaced. Both constructions
violate a guard with the same answers. Probes outside the trie of
T and E are absent or zero and cannot own a target, protect an
ancestor or reduce a residual. They can be dropped.

## A small dynamic program and an independent checker

Color trie nodes by cell, starting from black above the virtual root.
Any change needs a count probe. A probe may also keep the color, for
instance to establish positive support. A T leaf outside I must be
black and E must be white. This suffices to make white cells exact.
Allowing extra black cells with zero residual is conservative and
includes the coloring of every true certificate.

At each node store the minimum for each incoming color and one bit
indicating whether the subtree supplies positive evidence. Choose
node color and whether to query a count. Combine children with that
color by a two-state minimum over the OR of their evidence bits. Buy
a point absence probe when the second condition would otherwise fail.
Return evidence for any child evidence, mandatory exact leaf or
positive count probe here. Induction by children and the lower bound
give optimality. This uses constant states and linear transitions in
the trie size, plus building and sorting the trie and recovering the
probes. The relation to [Fitch's minimum-change reconstruction on a
fixed tree](https://academic.oup.com/sysbio/article-abstract/20/4/406/1673276)
is the two-color edge cost. Count balance, same-color queries and
strict descendant evidence come from the validation problem.

Use shape.minimum(inputs, empty, tree) on a successful reference.
On another snapshot call probes.proves(inputs, empty, leaf, count).
The two accessors must see the same valid snapshot and correct
inclusive counts. The checker recomputes residuals and support using
the answers alone. It can even use a probe set chosen for different
guards. On an inconclusive answer fall back to ordinary validation.
A zero count at a/b alone fails to exclude a leaf at a. If a/c is
already verified present, that same count suffices.

## Findings

On 76 small guard and tree combinations the oracle excluded every
one of 1,206 strictly smaller candidate sets over 15 probes via
counterexamples in 423 worlds. Of 32,148 rechecks on those worlds,
6,836 certified success, none falsely. Another 1,444 successful
worlds required fallback. Finite coverage supplements the proof.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf execution checked the
actual accessors, composed plan and final tree. Shape probes exclude
mandatory exact reads. Shared means one count per vacant name plus
one point probe per distinct strict ancestor without an exact witness.
The independent executor always used 1,612 shape checks.

| Assignment | Exact reads | Shared | Minimum | Trie nodes visited in planning |
| --- | ---: | ---: | ---: | ---: |
| One phase | 0 | 514 | 1 | 515 |
| Chronological three | 134 | 518 | 53 | 807 |
| Chronological four | 199 | 519 | 87 | 981 |
| 216 four-phase winners of WORK.md, each | 55–60 | 521 | 25 | 1160 |
| Each commit separate | 1324 | 594 | 310 | 40728 |

All eight three-phase winners used 53 shape probes. Thus the ties
within each old winning set persist for this additional charge.
Optimality against outsiders does not follow. The new prices depend
on other paths. These are query counts on successful inputs. Offline
planning, proof arithmetic, missed speculation, cache behavior and
index maintenance must be evaluated separately. In particular
replanning the entire tree at every commit looks unattractive.

Run python3.13 -B -m unittest test_shape from this directory.

Sat Dec 19 19:41:21 UTC 2026 parent 08f62dce125847e728cc1972923200f017c21ae40352f4b05278e3c3875591ac new 3fee6c5f2ebb308c724cabb448ce27c33ab3cd7572500312890376a3e5aab642 op 3344. Clean CLI MCP 2bb27f6 Slot19 verified all 343 retained and 3 additions modes bytes. Sync lifted 0. Vepo check scoped three files passed fmt only with host lockfile warning. 360 Python tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then python3.13 -B -P on oracle.py and panel.py here. Both outputs matched saved replays. Independent Sol shape_review confirmed the characterization and supplied normalized positive probe argument. Costs unknown. Next bound planning inputs by guard paths alone.

Evidence manifest SHA-256 c5a87c1139f20f648b0b08414f450cdc525cf584c680c83c89d64714a5d20d29.
