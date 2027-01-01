# Choosing a family of source edits

A menu fixes some edits on, fixes others off, and lets each remaining edit vary independently. Every combination must satisfy every supplied clause. The optimizer maximizes the worst signed gain among those combinations plus a credit for each optional edit. This is one way to trade a guaranteed score against room for later decisions.

Run Python 3.13 from research/possibility. This example compiles two inert byte maps. No assembled source is executed.

    from line_edits import compile_family
    from menus import menu, count_snapshots

    old = {"f.rs": b"fn f() {}\n"}
    new = {"f.rs": old["f.rs"], "g.rs": b"fn g() { f(); }\n"}
    family = compile_family(old, new)
    choice = menu(family.gains, family.clauses, credit=2)
    assert choice.optional == 1
    assert count_snapshots(family, choice) == 2
    assert family.materialize(choice.select(0)) == old
    assert family.materialize(choice.select(1)) == new

The line-level observation in EDIT_SEARCH.md is deliberately lexical. A mixture accepted by those constraints can still fail to parse, compile or behave as intended. Supply additional certified restrictions when the application needs them.

## Reading a result

The returned low and high masks are the smallest and largest selections in the menu. The optional mask is their difference. Bit i−1 represents edit i. Call select with a subset of the optional mask to add it to low. The guaranteed field is minimum total gain. Reward includes optional credits. Ties prefer more options, then smaller high, then smaller low. Credit must be a nonnegative integer. Set it to one plus the sum of absolute gains to maximize the number of switches first and the guarantee second.

Use on and off to fix edits throughout a menu. Supply anchor to insist that a specific full edit mask remains selectable. An impossible request returns None. For example

    rules = [(-1, 2), (-1, 3)]
    assert menu([3, 0, 0], rules, 2).reward == 4
    assert menu([3, 0, 0], rules, 2, anchor=7).reward == 3

The only best single selection is 7. Accepting it requires giving up the higher menu reward available by fixing the first edit off and leaving the others independent. For a different question, preference.py measures how a new restriction changes optimal scores over many objectives.

## How the guarantee is proved

Use two copies of every bit. Low implies high. A positive literal is guaranteed if its low bit is on. A negative literal is guaranteed if its high bit is off. Each clause must have at least one such guaranteed literal. Otherwise all its distinct variables can simultaneously falsify every literal within the box. This is the [shortest implicant problem](https://ktiml.mff.cuni.cz/~balyo/papers/sera2013.pdf) when only the number of optional bits matters.

Worst gain is the sum of positive gains at low and negative gains at high. Each credit pays for high and charges for low. After linear tie-breaking, use ranked from closure.py on these doubled variables. Pure implications need one maximum closure solve. Mixed ternaries can require exponential search. Testing just the endpoints is insufficient. Both 00 and 11 satisfy 1 implies 2, but selecting 1 alone fails.

## Counting distinct outputs

Two masks can assemble the same bytes. The optional bit count measures decisions. For an unmodified compile_family result, count_snapshots additionally counts distinct path-to-bytes maps projected by Family.materialize. It requires a fresh variable per hunk or changed file. Empty output denotes absence. Work backwards within each path, prepending fixed records and taking the union of the two possible prefixes for every optional hunk. A state stores whether the empty suffix is allowed and at most one edge for each next LF record. Merge equal first records by union of their child languages. Ending here and following each distinct outgoing edge give disjoint choices. Therefore counts add across these cases. The record encoding is unique and different paths use independent optional bits, so multiply their counts. Repeated variables across fragments or paths need a different counter.

The optimizer accepts at most 5,000 edits and 100,000 clauses including the additional ordering arcs. Pass a Work object from closure.py to inspect or cap solver effort. The language counter defaults to at most 200,000 interned states and 200,000 memoized unions per path. Limits raise OverflowError. The graph of suffix languages can grow exponentially. Logical limits do not bound total bytes, allocator overhead, integer widths or time. Test with python3.13 -B -m unittest test_menus -v.
