# Recover choices from a projected source map

`decoder.Decoder` compiles an inverse for the independent line choices made by `line_edits.compile_family`. The constructor verifies a sufficient condition from the bytes. It rejects uncertified boundaries with `ValueError`. Use it with trusted bounded families. It keeps a compiled copy of the alternatives and their following unchanged gaps.

From the repository root with Python 3.13

```sh
PYTHONPATH=research/possibility python3.13 -B - <<'PY'
from line_edits import compile_family
from decoder import Decoder

family = compile_family({"a": b"a\nb\nc\n"}, {"a": b"a\nx\nb\nd\n"})
inverse = Decoder(family)
assert inverse.count == 4
assert inverse.decode({"a": b"a\nx\nb\nc\n"}) == 1
for mask in range(inverse.count):
    assert inverse.read_promised(family.materialize(mask)) == mask
PY
```

* `decode` checks every path, byte and length. As with `Family.materialize`, empty content is represented by an absent key. A nonmember raises `ValueError`.
* `read_promised` assumes membership from separate evidence. It probes one byte or a remaining length per edit, plus a mapping lookup and length accounting per path. Under that promise the number of byte probes is `inverse.probes`. It can silently yield a wrong answer on arbitrary input.
* `count` gives the number of distinct projected maps before any clauses are checked. The same injectivity applies to any subset of masks. To address a [balanced family](BALANCED.md) from bytes, first use `mask = inverse.decode(snapshot)`, then `rank = menu.encode(mask)` for a menu on exactly these bits. Repeated or tied choices need a separate mapping to the raw hunk indices.
* The recovered mask is relative to these endpoint bytes and this alignment. A match cannot authenticate edit history, availability or saved identity. None of these functions acquire a revision, run a parser or evaluate the lexical constraints.

## Why a local test suffices

Attach the following unchanged gap to each alternative. At all except the last choice require a mismatching byte before either alternative ends. The final choice may instead use different lengths. Two selections differing first at this choice yield different bytes or a different final length. Recording the first mismatch makes decoding immediate. Strict decoding additionally checks the entire chosen word including its attached gap. Compilation and validation are linear in the represented bytes plus records and paths, assuming standard mapping operations. The cost of finding an alignment is separate.

## Why the pinned line matcher passes

For CPython 3.13.12 with `SequenceMatcher(None, a, b, autojunk=True)`, consider exact LF records and the [matching algorithm](https://github.com/python/cpython/blob/v3.13.12/Lib/difflib.py). In each recursive rectangle choose the longest contiguous equal seed of eligible records, breaking ties by earlier old start then earlier new start. Popular records may be excluded from seeds. Extend maximally through equal records, popular or otherwise. An empty seed starts at both lower bounds. This argument assumes no user-specified junk predicate.

Let U,V be a pair of intervening alternatives and M the following matched block. Use the first constituent C of M if adjacent matches were merged. Both starts of the differing gap lie inside or at the lower bounds of C's search rectangle, since those bounds come from the file starts or the ends of earlier matches. A seedless C starts at both lower bounds and cannot have an intervening nonempty difference.

If U is shorter and UM is a prefix of VM in records, C occurs in the second input earlier by the length difference, with the corresponding position in the first input unchanged. The entire original seed would be eligible at this earlier location within the same rectangle, contradicting its tie rule. The opposite strict length inequality would improve the first start. Equal lengths under prefix comparability would give U=V. A nonempty equal gap contradicts maximal left extension, and a final equal residual would have yielded another match even with only popular records. Thus all nonfinal choices have a mismatch. At the last choice the unequal records give unequal bytes or different lengths. Before any later differing block, the gap ends in a complete LF record, so record prefix incomparability also gives byte prefix incomparability. There is no ambiguity from an unterminated final record.

Tie order matters. Matching the sole line of a one-line file to the middle of three identical lines creates two independent insertions with the same result when either is selected alone. This is a longest match. The pinned algorithm picks the first occurrence. The constructor checks the byte condition independently of any library version.
