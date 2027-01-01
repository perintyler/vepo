# Verify five migration bounds from two Rust source snapshots

From a Vepo Slot run

    python3.13 -B research/possibility/visit_proof.py

Use Python 3.13, a C compiler, and the two local Cargo archives pinned
in trace_model.PACKAGES. The command verifies both archive hashes and
compiles a temporary parser helper. It never compiles or runs the mixed
source. The original search, a SAT solver and the experiment archive are
unnecessary. The inputs are the two Git objects in visit_route.REFS,
attached.json and the 439-byte list of proposed obstructions in
proof_cores.json. The checker also uses a fixed visit as a proof hint
and verifies its component. Use only trusted, bounded inputs.

For this source pair the checked optima, in priority order, are

| Quantity | Minimum keeping all earlier minima |
| --- | ---: |
| Distinct files in the largest batch | 8 |
| Files visited more than once | 15 |
| Total file visits | 167 |
| Atomic batches | 21 |
| Largest sum of complete post-write file lengths in a batch | 437,037 bytes |

Total byte volume was not minimized. The order of the objectives matters.

## Family

Each changed Rust file under crates contributes an ordered sequence
of fragments. Use the named, locally error-free top-level item kinds
listed in item_family.KINDS. Permit a cut on the LF immediately following
an item when non-whitespace follows that LF. Also allow file endpoints.
An error elsewhere in the file does not veto a cut. The reader reports
26 root error flags for the changed inputs. This is a fixed structural
segmentation and makes no validity claim for the grammar or its output.

Align the two segment lists using Python SequenceMatcher with autojunk
disabled. Equal runs are constant. Each other old segment disappears
once and each other new segment appears once. Within a replacement,
old segments precede new ones. A changed file with an unfinished last
line uses a whole-file switch. All 2,182 switches are monotone. A batch
pays for each file containing a switch in it, even if the net bytes would
be unchanged. The actual upper witness also changes bytes on every visit.
Omitted and empty files coincide. Only batch boundaries are observed.

## Source constraints and upper witness

VISIT_ROUTE.md and ATTACHMENT.md define the file and record observations.
They are lexical and depend on LF records. Declarations are scanned with
multiplicity, even if identical. Exclude simultaneous providers of a
retained name. For each occurrence of an eligible use, require at least
one provider with a path and line seen with that use at an endpoint.
Each outlined module requires some active nonempty fragment on its only
possible child path. Every active explicit prefix in an attached file
requires all edges to its destination. To encode attachment, choose one
enabling guard per source ancestor edge and imply each destination
edge's disjunction from that choice and the use guard.

The command checks the route bytes directly, then reconstructs switch
times from its visit streams. The 2,826 resulting clauses all have both
signs. A clause is satisfied at every boundary exactly when its earliest
positive switch occurs by its latest negative switch. Otherwise a boundary
has already lost every negative literal without gaining a positive one.

## Lower proof

1. Propagate independent singleton assumptions as bitsets through clauses
   with one positive literal. Use the dual on clauses with one negative
   literal, reversing the resulting implication direction. An implication
   forces the antecedent switch no earlier than its consequent. Mutual
   reachability forces simultaneous activation, giving the width bound.
2. A file visited only once has all its switches equal at every boundary.
   For each proposed obstruction, identify the switches within every
   member file and include binary implications newly exposed by substitution.
   Reject the proof unless a component would require more than eight files.
   Every schedule therefore revisits a hitting set. Enumerate every minimum
   hitting set by branching on one uncovered obstruction and memoizing the
   residual families. Completeness of the obstruction list is unnecessary.
   All 280 minimum sets have size fifteen. Tying each complement leaves two
   candidates under this test.
3. On each candidate, recompute the implication graph after substitution.
   If two switches on one file are comparable, every switch in their
   inclusive order interval would join them if tied. More than eight
   distinct paths force strict order. A chain of three strictly ordered
   switches on one path proves the need for a third visit. Thus at least
   151 + 15 + 1 visits are necessary and ceiling division gives 21 batches.
4. Propagate lower and upper local visit ranks through these weak and
   strict orders. An implication forces the antecedent's latest possible
   visit no earlier than the consequent's earliest possible visit. For
   each visit count the lengths of fragments definitely live after it.
   A final visit always writes the destination buffer.
5. Each batch must contain at least seven visits since the other twenty
   can cover at most 160. The forced component containing the second visit
   to path 104 needs a companion. Try each possible partner. Include every
   visit on an order interval forced simultaneous by this tie, rejecting
   repeated files and over-capacity groups. Any actual partner must survive.
   The smallest lower bound in each profile is 437,037 bytes. The checked
   witness attains this value.

The proof conditions on the exact family and observer. It does not
establish name resolution, successful builds, behavior, an optimum over
arbitrary source rewrites or physical storage costs.
