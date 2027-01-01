# Check shared edit decisions

Call `linked_difference(first, second, nearest=True)` on two sequences of stages. Each stage is either a singleton (word,) or a triple (name, zero_word, one_word). A word is a sequence of hashable tokens. Names are hashable and bind the same bit everywhere in both plans. Either arm can be empty.

The result is None exactly when every assignment emits identical words. Otherwise the result is a distinguishing dictionary on the union of names. The empty dictionary can be a witness. With nearest=True the witness minimizes the number of bits set to one. Swap arms consistently to change the reference assignment. The default finds any witness.

The checker compares exact integer word encodings using a sum of products with one factor for each name. It uses quadratically many arithmetic operations in explicit input size and a linear number of live integers. These are big integers. The nearest option can add a multiplicative factor proportional to the number of names to their bit sizes. No resource guard is imposed. For small numbers of names direct replay may be cheaper.

The result preserves the final word under all bit assignments. Any later restriction of the assignment space is safe for equal plans. A difference outside a restricted space may be irrelevant there. The API does not model intermediate effects, guard evaluation costs, missing choices or tool failures.
