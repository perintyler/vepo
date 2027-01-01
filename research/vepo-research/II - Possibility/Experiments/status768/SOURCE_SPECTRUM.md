# Addressing every source image by minimum physical distance

Use the environment and revision mapping in [SOURCE_IMAGES.md](SOURCE_IMAGES.md).
Run from the Slot root. The default input is the constructed
`effect_example.json`. The default distance is the smallest distance with
the most distinct outputs.

```sh
python3.13 -B research/possibility/source_spectrum.py --last
python3.13 -B research/possibility/source_spectrum.py --distance 54 --rank 0
python3.13 -B research/possibility/source_spectrum.py --distance 784 --last --delay 8
```

The default input has 732 populated distances from 53 through 784. At
distance 53 there are 211344603217920000 distinct outputs. The first mode
is 426. The last rank there with default delay changes 446 labels on 73
paths for 188464 labelled bytes. A label denotes one occurrence. Labels
can have identical or overlapping source text. The byte bill sums their
individual lengths.

## Contract

Start with an assignment satisfying the base theory. Fix its occurrence
activities. Each caller condition must also be an observed conjunction.
Require the final grounding theory and unchanged caller activities. Group
final assignments by the set of labelled activities that change. For each
set, take the minimum number of switch differences over all admissible old
and new realizations, including hidden aliases on both sides.

`counts` maps each populated distance to the exact number of these sets.
`total` sums all classes. The selected distance and zero-based rank identify
one set, returned as `xor`. Keep the model, ordering penalty, revisions and
implementation fixed when reusing ranks. The [nearest index](SOURCE_NEAREST.md)
has its own ordering. `--delay` changes the interleaving of hidden and
visible variables. It can affect work, coverage and addresses.

The command verifies the inverse address, solves a separate optimization
problem with the selected activity vector pinned, and audits the resulting
source mask. The nested audit status `verified` refers to that selected output.
An arbitrary distance can be larger than the global minimum. The model is a static source abstraction. Parsing, building,
testing and behavioral equivalence of mixed source require separate checks.
An empty layer and an invalid rank have distinct statuses. A resource limit
gives `unknown`, which carries no infeasibility conclusion.

## How the index works

The interface in `effect_spectrum.py` accepts the same five source arguments
as the nearest index. Given an index and a fresh `order_blocks.Work` counter,
`select(distance, rank, work)` returns a frozen set of changed occurrence IDs.
`address(changes, work)` returns the pair of integers. Invalid requests raise
`ValueError`. An infeasible instance has an empty count map.

A message groups forgotten visible assignments by their remaining cost
function after minimizing the forgotten hidden decisions. The edge-valued
diagram subtracts each finite minimum and records that offset separately.
Join messages on disjoint forgotten domains by adding their cost functions.
Each hidden pivot takes a pointwise minimum, even on ties. Each visible pivot
keeps both labelled alternatives. Group only equal normalized responses.
This permits interleaved elimination using current degree plus the delay for
visible variables. A separate mapper expands signed equivalence classes.

A shared polynomial circuit counts offset multiplicities. Add alternatives,
multiply independent products and shift exponents by extracted constants.
Keep the labelled derivations separately even if their arithmetic is identical.
A rank splits by ordered sum branches or by increasing left distance in a
product. Within a product block the right rank varies fastest. Reverse the
calculation for the inverse address. This combines
[bucket elimination](https://ics.uci.edu/~dechter/publications/bucket-elimination.pdf),
[projected counting](https://arxiv.org/abs/2305.19212) and
[algebraic counting](https://arxiv.org/abs/1211.4475).

For a boundary of w Boolean variables and integer prices up to C in total,
there are at most (C+2) raised to 2^w cost tables including forbidden values.
Joins can take the product of the two numbers of groups. The implementation
bounds diagram nodes and arithmetic gates at 160000 each, labelled derivations
at 200000, memo entries at 260000 and cumulative coefficient slots at two
million. Other limits include 8192 degree and coefficient bits, 40 million
convolution pairs, and a periodic 360 MiB process high-water check on macOS
and Linux. The periodic check can miss a transient allocation until the next
sample. No claim of polynomial work for unrestricted inputs.
