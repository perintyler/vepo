# Which continuations can expose a score?

Suppose every new vertex must name one or two parents. We can test a history by asking whether an ID below the old bound wins among distinct new leaves. We can even run the test after removing duplicate and ancestral inputs.

For a word with at least two positions, let a be its first label and s the cost threshold. Put the competitor T above all old IDs. Give T a path of s+1 edges down to a. Give the special input parents a and the far end of a chain of length s above T. Each remaining input names its old label and T. Clone each position with its own unary leaf.

An old sum m becomes m + 2 × word length. T competes at s + 2 × word length. An old ID wins ties with T. Every new route through T to an old candidate exceeds that cutoff. Every intervening chain label below T loses to T. Each target bit therefore asks whether that old ID won with cost at most s.

For two disjoint roots 0 and 1, use the word [0,1] and s=1. Before cloning, T costs 3. Shorten the attachment to a single edge. Now 0 costs 1+2, ties T and wins, despite having no common old path. This is a sharp control for this layout.

- `Envelope.Attached.general` adds visible reachability to recover full substitution on arbitrary bounded rows. With zero self distances and strictly positive off-diagonal distances, `diagonal` needs only the tests.
- `Fork.sharp` compares two rows with common hidden ID 2. Doubling distances changes the scored answer, while every unary winner stays the same.
- `partialLaw` needs successful tests at actual winning scores on both sides. `criterion` characterizes exact identification from corrupted reports by disagreement outside two permitted error sets. It does not compute a decoder.
- `complete` retains every refusal and all successful bits. `signatureLaw` equates this code with the schedule and history signature under coverage. `replay` assumes a legal cold trace, capacity bounds and nonincreasing per-item size.

The CLI fixture checks an important limitation. An ancestor and its descendant can compose to the descendant alone. This model allows a fresh merge naming both. The ordered ID supply, unrestricted creation of such edges, status choices and cache weights require separate implementation evidence.

    python3.13 -B research/lean/library.py check Envelope.Attached.replay
    python3.13 -B research/lean/attached_controls.py

