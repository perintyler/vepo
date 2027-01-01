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
