# Minimum-cost binary edit programs

Use `frame_binary(stages, header, token_cost=None)` from frame.py. Pass token_cost by keyword. The observer and inputs are as for normalize_binary. Outputs are tuples of ordinary menus with one or two token tuples each. Empty alternatives and duplicates are allowed. The empty program emits the empty word once.

Minimize the additive storage of all tokens in all arms plus the specified positive integer overhead per singleton menu. Any fixed binary overhead may additionally be charged because the product's total multiplicity fixes the number of binary menus. Token costs must be positive integers and default to one. For example, with singleton header 9 and uint32-prefixed byte tokens use token_cost=lambda x: 4 + len(x).

The optimizer computes both extreme placements of binary choices by opposite normalizations. Between two consecutive placements it can store the intervening literal text once with a header or twice inside a neighboring binary choice. A linear partition algorithm picks the placements and emits the resulting menus. Ties can have multiple best representations. Token operations are linear in input length including menus. Bytes, framing widths and integer arithmetic should be costed separately when they are large.

Only output multiplicities count. Binary positions, arm order, timing, provenance and dependency checks are outside this contract. This function neither serializes data nor enforces size limits of a particular encoder.
