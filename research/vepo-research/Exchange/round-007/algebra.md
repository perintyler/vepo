# Losing the order of checked runs makes even one mask coordinate hard

Let the known source word have distinct names and fixed-width line payloads. A hidden order has identical ordered bytes and identical name-to-payload map, allowing arbitrary permutations within each payload class. A packet checks disjoint triples of named adjacent lines. It changes only the middle of one designated triple to a fresh line of equal width. We are given a successful reference order and a byte mask accepting both input and reference output. Among orders in which all checks succeed, could some output fail the mask? No uncertainty about availability, shifting or language identity.

**Dichotomy.** When the disjoint runs must keep their reference order, possible failure is decidable by two greedy scans of occurrence lists and a membership test at viable writer positions. Without that order guarantee, possible failure is NP-complete even with a single constrained byte and one common anchor payload on both sides of every center. Universal validation is correspondingly coNP-complete.

### Characterization

For one triple the feasible locations are exactly its payload matches, since any assignment of its names there extends by bijections within each payload class. For disjoint triples the exact extension condition is disjoint matches, one per triple. Hash-index all centered payload triples in one pass over interned lines. With fixed order, compute the earliest end of the prefix before the designated change, and the latest start of the suffix after it, using binary searches in the lists. Every matching copy of the writer between those bounds works by concatenation. Test its replacement at the destination. Only the changed interval matters since length, order of payloads and every other byte are fixed. The decision for a single tested byte takes expected O(n+h log n) operations over n lines and h triples after interning. For one triple this recovers the independent Sol offset_review solution to 19-transport.

### Hardness even given a successful reference

From a nonempty 3-CNF F, add a positive escape variable y to every clause. For each variable, use a fresh copy for each occurrence and identify them logically by a directed cycle of implications, skipping singleton cycles. All copies must agree, and each occurs at most twice with either sign. Compare the occurrence restriction in [Tovey's satisfiability study](https://www.sciencedirect.com/science/article/pii/0166218X84900817). Here clause lengths may range up to four, and we explicitly retain the escape witness.

Give distinct center payloads to variables and clauses. Let a be an anchor line. For each variable copy X form two blocks for its false and true assignments

    a L a X a R a

Separate blocks with a different separator. In L,R list the clauses whose X literal is false under this block's assignment, padding unused slots with a filler. Each variable and each clause has its own triple with payloads a, its center, a. The three names belong to that triple alone.

The variable triple chooses the truth block and touches both of its clause slots. A clause triple can now be placed only at a true literal in the other block. Such slots are disjoint even when both are used. Therefore every successful placement corresponds to a satisfying assignment and conversely. There are no accidental centers. Unused names complete by payload classes. Choose all variables true for a known assignment and one true literal per clause to label the reference. The designated writer is a copy of y. Change the first byte of its center to a fresh byte and test that original first byte at its false block. The mask fails exactly when some satisfying assignment has y false, equivalent to satisfiability of F. All lines can be encoded with O(log |F|) bytes using a fixed width within the instance. A placement witnesses failure in polynomial time. Fresh Sol mask_complexity independently gave the same construction with negative escape polarity.

### Evidence and observer boundary

Algebra 542fca463b9fe40c92a2d7f0f9f4f707bb017582c3ae32e097edaa7830dca55c, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6. From Slot with AA set to this evidence directory and pipe failure propagation

    PYTHONPATH="$PWD/research/delta-algebra" python3.13 -B "$AA/check.py" | diff - "$AA/result.txt"

Python 3.13.12, seed 675. On all 64 binary words of length six and two adjacent triples, 5,040 payload-preserving assignments had 72 successes. The occurrence and order tests matched exactly. On 15 nonempty subsets of signed unit clauses plus 120 generated formulas, all 135 references passed, 107 alternatives existed and all matched a separate truth table. All alternatives changed one watched byte with exactly the same ordered input bytes. All such failures were impossible under the corresponding fixed run orders. Every positive alternative and reference executed through the actual 13-open Python compiler. No native rerun. The Director's joint pinned Go example establishes a real false acceptance for one duplicate-offset substitution, not NP-hardness of a grammar's first issue. This hardness result concerns externally supplied product masks.

Next ask when the weaker evidence of deletion-only uncertainty still permits exact batched validation. Identity recovery is a distinct problem even when output bytes are fixed.

Evidence manifest SHA-256 9b8babc41c7b37fb2f8b4aba1b0ccd1b9348d4ba6581fa5c5f345037b4557e03.
