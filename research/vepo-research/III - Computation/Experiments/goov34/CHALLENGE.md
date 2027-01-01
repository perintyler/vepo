# Independent challenge to the two-menu Go grammar construction

The pin's grammar productions support the orthogonality predicate for a guarded single initializer. A padded bare opening parenthesis works in that setting, but treating it as a comma-forbidding fragment in an arbitrary surrounding context is unsound. The equal-width unary-plus refinement below makes the boundary explicit. This is a source-grammar argument. It leaves native diagnostic behavior and finite parser limits open.

## Construction

Use the fixed file prefix `package p; func f(x int) int { return x }; var result = ` and a fixed final `;\n`. Write the intervening initializer as `L(a) + "0" + R(b)`, where `+` in that formula denotes byte concatenation.

- `L(a)` concatenates `f(` for a zero and `+(` for a one, in increasing coordinate order.
- `R(b)` concatenates ` )` (ASCII space then right parenthesis) for a zero and `,)` for a one, in decreasing coordinate order.

The two menu spans have width `2d` bytes each and the retained middle has one byte. The width includes each literal space. For distance zero the construction is a constant initializer and the orthogonality decision is trivial. For distance one the resulting initializer and paper verdict are

| a | b | Initializer | Complete grammar derivation |
|---|---|---|---|
| 0 | 0 | `f(0 )` | Yes |
| 0 | 1 | `f(0,)` | Yes |
| 1 | 0 | `+(0 )` | Yes |
| 1 | 1 | `+(0,)` | No |

## Why alternative parses preserve the predicate

The fixed `var result =` boundary requires an initializer expression list. The ordinary variable form consumes `=` and the remaining wrapper terminator follows the entire balanced initializer. No comma in a proposal occurs at depth zero. Under the case-specific expression alphabet, the list must consist of one expression.

Every opener in the initializer comes before the central literal and every closer comes after it. Parentheses occur only as balanced pairs in the applicable productions. In any complete derivation each opening token therefore closes at its uniquely matched right parenthesis. A comma immediately before that closer belongs to that pair's interior. It cannot separate expressions in an outer list. It also cannot separate two arguments in its own pair, because the next token is its closer.

The only applicable expression forms that introduce parentheses here are grouping, ordinary call and type conversion. Calls and conversions both permit a final comma. The special calls require `new` or `make`, indexing and instantiation require brackets, selectors and assertions require a dot, composite literals require a brace, and a function literal requires `func` and a body. No variadic marker or extra can consume a comma. A parenthesized type could only be useful here as a conversion type preceding another opening parenthesis, which would require an opener after a closer. The unparenthesized type form that can start with the literal token text `f` is a type identifier, so `f( … )` may also admit a call-versus-conversion ambiguity when grammar annotations are erased. Either interpretation keeps the same delimiter ownership and permits the comma.

At a one block the `+` token is directly after the initializer `=` or after the previous opening parenthesis. It has no left operand at that delimiter depth, so it is unary. The next token `(` begins its operand. At that point there is no preceding callee or type inside the operand. A parenthesized expression followed by a call or conversion would again require an opener after a closer. Thus this opener must introduce grouping, whose interior is exactly one expression. A comma at that coordinate has no production.

For the reverse direction, start with the integer literal and build outwards. At a zero block use a call of `f` with one argument and the indicated optional trailing comma. At a one block use unary plus of the grouped expression, possible precisely when its suffix omits the comma. Hence a complete source-grammar derivation exists iff `a[i] * b[i] = 0` for every coordinate. For example, `f(+(0,),)` fails at the inner pair even though the outer comma is legal. The same argument works for a bare padded opener ` (` when it occurs at the prescribed expression start or immediately after a prior opener. If the retained prefix instead ends in a callee, `f` followed by ` (0,)` forms a call. Equal byte width and local parentheses alone are insufficient to establish ownership.

## Scope and direct evidence

The source inspected was Cargo's pinned `tree-sitter-go-0.23.4/grammar.js`. Line references identify the productions used in the argument.

- Lines 22–29, 70–73, 85–95 and 848–852 give operators, ordinary terminators, extras, conflicts and identifier aliasing.
- Lines 107–127, 158–162, 185–202, 210–217, 240–252, 285–309, 445–446 and 538 give the fixed wrapper, declaration initializer, expression list, types and return statement.
- Lines 648–715 give the expression alternatives, grouping, and the ordinary and special argument lists. Lines 717–791 and 810–839 supply the required tokens for competing forms, including conversion and unary plus. Line 885 gives integer literal tokenization.
- The generated `tree-sitter-go-0.23.4/src/parser.c`, lines 7–9, identifies ABI version 14, 1425 states and 29 large states. Its lines 632–636 alias the special argument-list node to the ordinary public node name. That node name alone cannot establish a derivation.

The negative half excludes every recovery-free derivation even in the underlying productions with precedences and conflict annotations erased. That is stronger than excluding the preferred valid parse, but a wrapper's diagnostic projection may suppress some native recovery artifacts. The positive half constructs a derivation in the productions. Source inspection does not certify that the generated parser reaches it or preserves it through conflict handling at all depths or in an incremental run. A native check would separately need to pin the loaded parser, the actual verdict and full recovery policy, the edit/span semantics, and the supported resource envelope. The reference Go language is a distinct target. In particular the pinned grammar explicitly allows top-level statements at lines 107–115, so reference-language acceptance cannot establish native acceptance. The wrapper gives ordinary Go syntax without relying on top-level expression snippets. No Go compiler behavior was measured.

A materialized instance takes `O((|A|+|B|)d)` bytes and writing time under an explicit byte encoding of both menus. This supports the conditional reduction to a single existential verdict for a faithful unbounded recognizer of this family, with the usual dimension and preprocessing requirements of the chosen Orthogonal Vectors hypothesis. It gives no finite native lower bound or per-proposal hardness claim. No cases were executed, no build or benchmark ran, and no external resources were used. Native operation counts, inference counts and monetary costs are unknown.
