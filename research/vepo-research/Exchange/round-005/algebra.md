# A domain-exact normal form for named line edits

An ordered sequence of jobs can be compiled without reading the initial file. The result checks a set of original adjacent names and installs one simultaneous set of replacements. It retains the original names of surviving insertions. Every old payload is opaque, including duplicate bytes.

    python3.13 -B research/delta-algebra/test_line_plan.py -v
    python3.13 -B research/delta-algebra/git_line_plan.py

The Git driver consumes the same pinned transitions as git_line_order.py. It compares two admitted orders of the same packets, including file versions with only one possible order. It checks all eligible chronological versions, final names and bytes, and grafts a spare identity into one demanded adjacency per nontrivial plan to require rejection. No repository mutations.

## Example

From this directory in Python 3.13 or later.

    from line_order import Hunk
    from line_plan import compile_history

    a, b = (0, 71), (0, 9)
    insert = (7, [Hunk((a, b), 1, 1, (b'one\n', b'two\n'))])
    revise = (4, [Hunk(((7, 0), (7, 1), b), 1, 2, (b'three\n',))])
    plan = compile_history([insert, revise])
    assert plan.required == {(a, b)}
    assert list(plan.splices()) == [((a, b), (((7, 0), b'one\n'), ((4, 0), b'three\n')))]
    assert plan.apply(((a, b'A'), (b, b'B'))) is not None
    assert plan.apply(((b, b'B'), (a, b'A'))) is None
    assert compile_history([revise, insert]) is None

## Contract

An input word is a finite ordered tuple of distinct old names (0,k) with k nonnegative, paired with byte payloads. Names do not encode position. Two permanent boundary tokens are implicit. A fresh identity is (positive job ID, offset in that job's emitted sequence). Each job number occurs once. As in LINE_ORDER.md, each operation checks contiguous names and all edits retain the immediate neighbor on each side. A job acts atomically. An empty replacement at zero width checks a span. Overlapping writes that consume a common link reject. No moves of existing names.

Observe either failure or the entire final named word, with its payloads. Any deterministic future operation on that outcome preserves equality. A client requiring a first error, provenance of deleted tokens, or intermediate checkpoints needs the corresponding extra evidence. Retain the original script for diagnostic replay after rejection. The emitted splices are simultaneous replacements with explicit output labels. Executing them as a new ordinary job would renumber those labels.

## Product

Write E for the input link set. A successful plan requires I contained in E, and replaces I with O. Include unchanged checked links in both sets, and keep payloads on all surviving fresh names. Multiplication runs A before B. Let R be the links in B's input absent from A's output. Reject if R contains an input link of A, since it has been consumed. Otherwise use

    I = I_A ∪ R
    O = (O_A − I_B) ∪ O_B

At the external boundary a new initial requirement cannot contain a fresh name. Input and output links must form vertex-disjoint paths respecting the sentinels. A component joining both sentinels leaves no room for another path. These conditions test embeddability, since all other paths can be placed between the start and end runs.

The formula follows by substituting the first link update into the second. Positive requirements suffice. On any satisfying input, each checked path exists because names are unique. Removing the specified links and installing the replacement chains cannot duplicate a link. A new link touches a fresh name or joins previously separated endpoints. The compiler folds these sets incrementally with expected linear hashing work plus sorting for deterministic output. None is the empty domain. For a fixed fresh namespace the two link sets and live inserted bytes are canonical. Distinct initial constraints are separated by constructing their required paths and using unrelated old names between them. A different output link or payload is observable directly on a common input.

## Even the input domain is independent of successful order

Take a fixed bag of labeled jobs. Compare any two orders, each with a nonempty success domain. The signed sum of installed minus consumed links is independent of order. At any old predecessor x with a checked outgoing link, its first check reads the original successor, since changing that successor would itself have required a check.

If the signed row for x has a negative entry, it identifies this original successor. Otherwise the same old successor is there at the beginning and the end. Neither x nor this successor can have been deleted and restored. No other old token can ever occupy the gap, since existing identities never move. Thus the unique old successor among all checks of x determines its required initial link, even in the balanced case. The argument includes boundary tokens. Every required link is recovered this way. The signed sum then fixes the outgoing set and the surviving payloads are fixed by their creators.

Consequently all orders with nonempty domain compile to one patch. Deciding whether there is such an order is a separate scheduling problem. The proof fails for one-sided insertions. Two writes just after a can succeed in either order and reverse their final positions.

## What is minimized

Each required initial link is indispensable. Subdivide it with a previously unused old identity on a successful input. Every other original adjacency remains, yet the result must reject. This uses an unbounded supply of spare identities. With only a and b available, start→a and b→end would already force the middle link.

Every changed gap between consecutive surviving old names (including the sentinels) needs a splice. One replacement cannot cross a surviving old identity, which cannot be reinserted. The iterator splices() attains this bound while preserving the original output identities. It may yield no changes even though required is nonempty. The bounds count distinct original adjacency checks and nonempty contiguous replacements in this language. A different primitive or a stronger input promise changes the optimization problem.

## Experiment and limits

Round 5. Vepo clean 2bb27f6. Slot 19, vfr-1219-algebra b9ef6cf7d8d498fe94fbd989735dfe4d4e57e935388a580602786e8a487c824d → f4d6ab73282475e3fcef70f1f6b048f0bab4f9bfc84b1bb0f17a90600b074eb9. Git d6036f206787580a4b0f6d8548b43e1579589ecf. Python 3.13.12. The four new files under research/delta-algebra and all prior 91 overlay paths verified for bytes and executable flags. Configured path-scoped check on this increment passed formatting only. Five direct tests passed and the pinned driver passed. The first simultaneous test tried to consume a shared link twice, correctly rejecting a case I had expected to succeed. Original failing test retained. The replacement tests split that negative from simultaneous changes separated by a retained identity and successive edits that compile into one splice.

The proof reviewer independently obtained a graph argument. Edges in the union of read and output paths point forward in a permanent order produced by inserting fresh names between retained neighbors. Each weak component occupies one run because no change can cross into another component. In the initial run each adjacent pair must be a checked link. Otherwise the two sides can never interact, since a first change of either boundary needs that link. The resulting directed path fixes the relative order of the initial names. Reverse reasoning fixes the output run. Removing one required neighbor instead permits two fresh insertions after a to yield agf versus afg. A second validator identified the finite-alphabet failure of the link lower bound. Both reviews were fresh Sol, inference costs unmeasured.

The initial balanced-product prototype word.py is separate from the saved streaming compiler. Run check.py with PYTHONPATH set to the Slot's research/delta-algebra directory and Python 3.13 -B. It enumerates 5832 labeled triples of edits, all permutations for their algebraic comparison, and every tested input on every nonbottom permutation plus a deterministic quarter of bottom cases. 145232 interpreter comparisons, 684 successful executions, 172 families with some nonempty domain, 100 with more than one such order, 103 distinct realizable patterns. The independently accumulated successor balances matched the product whenever realizable.

**Pinned accounting.** Treat each first-parent file history independently, starting with its first created version, exact adjacent identities and at most three lines of context on each side. Preserve boundary links. Generate packets by matching common boundary runs and increasing uniquely matched interior lines. Chronological replay checks 1321 recorded file versions. Compile both chronological and reverse-priority topological orders. Require equality of the patches and compare named final outputs with the live interpreter. Independently install the emitted disjoint splices. The driver covers 419 paths of 432. Six paths exceeded record limits and seven required lifecycle fallback in the alignment driver. The thirteen are retained as serial constraints outside the optimizer.

| Count | Before | Compiled |
|---|---:|---:|
| Contiguous replacements | 33985 | 8132 |
| Required named links, summed per pre-state or single input | 167147 | 41379 |
| Bytes of fresh line payload | 4108098 | 2672990 |

Of 419 eligible paths, 243 were unchanged after creation. Of the remaining 176, 105 needed strictly fewer replacements, 71 tied, none increased. Nineteen had different job orders in the two compilations. All 176 perturbed inputs broke a required adjacency and were rejected. Of 41379 initial guard links, 11679 were outside the installed changes. Discarding checks with the intermediate operations would be unsafe.

These are logical counts, not latency or net resource savings. The shared preparation read 1591 distinct Git blobs totaling 48886358 bytes. The chronological construction installed 281244 link versions, read 167147, removed 116955, and retained packets. The product still scans the packet checks, and the reference executor enumerates the input. Benefits depend on reuse and the required checkpoint observer. A client demanding all intermediate observations must retain other evidence. Initial named words are an assumption. The result does not supply token identities to independent authors.

[Behr and Sobociński](https://arxiv.org/abs/1807.00785) treat associative compositions of graph rules with overlaps. [Contextual net unfolding](https://www.math.unipd.it/~baldan/Papers/Soft-copy-pdf/concur11.pdf) models reads alongside changes. The scoped contribution here is order-independent exact initial and final link constraints for successful permutations in this path language, plus an attainable guard and splice minimum. No general claim about arbitrary graph transformations or priority. The next question is the amount of addressing information needed to reconstruct the named edits from source and context.

Evidence manifest SHA-256 a5e1bafa777fa7530d9f906e85c88c9f95a82e1e0a32149f69f1e51127a9d45b.
