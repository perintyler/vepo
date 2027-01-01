# A positive-history compiler for safe reordering

Saved 872f951abc3f1d0ab7742670e76f8fe4dd143e23585f670355db71291bad4e38, parent 4504f4f78106c2d1a4d98053e04aa7df3c3ca12eabd6b8de003028637c97d77c, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Added research/foundations/passing.py, test_passing.py and PASSING.md. CLI clean 2bb27f6. Assigned Slot sync, guarded edits, full revision reads, contents and modes verified. Configured gate ran cargo formatting only, no Rust tests or Clippy. 104 Python syntax files clean, 244 tests and documentation example passed.

## Two conclusions from the same evidence

A Panel records complete schedules whose every prefix is assumed to pass one fixed set of rules. Each rule may mention ordered checkpoints and at most two other actions. Verification depending on hidden histories, including the peer effects motivating F240, would need further state before this model applies.

Panel.obstruction implements F251. Complementary columns at a checkpoint admit a compatible rule placing that checkpoint between a pair. Otherwise a cycle of unobserved precedence violations among equal columns locks all cycle members together across that checkpoint. The code handles the exceptional exterior gaps by combining a single edge on the other side with its available reverse. Sol locks257 confirmed the construction. When a witness exists, the implementation builds concrete legal orders on opposite sides by topological sorting at the exterior gaps, checks all positive histories and verifies the failed connection with F250. Absence of a witness certifies that every compatible system has connected legal orders. See F251 for necessity via the F247 implication graph.

Panel.strongest forbids all unobserved pair patterns within each gap. The guard for a gap names the adjacent checkpoints, as applicable. This model accepts every supplied history. Since any forbidden pattern of a compatible model has never appeared, the compiled model implies every such rule, including unary patterns by completion with a second action. A path between given positive endpoints is guaranteed across all consistent systems exactly when that strongest model connects them. This can hold even with an obstruction elsewhere. The implementation requires at least two free actions and one checkpoint, at most 48 total. The strongest compiler raises beyond 512 generated rules.

The design and parity functions instantiate F251 and F254–255. Their outputs are proposals before evidence collection, with no assertion about actual prefix success. The shared-label and independent-role results apply to the prescribed sampling models only.

## Audit

From the Slot use Python 3.13.12 -B -P with PYTHONPATH set to absolute research/foundations and the absolute path to offline.py, seed 257. Enumerate all positive triples with replacement on two free actions and one or two checkpoints. Independently enumerate every set of gap pair prohibitions compatible with the initial and final states. Among 420 panels, 268 certified universal connectivity and 152 had explicit obstructions. All matched enumeration. The endpoint checker was also compared with direct swap components of all orders exposing only patterns in the observed union.

Among 1000 larger seeded panels, 417 certified connectivity, 223 admitted obstruction with first and last supplied schedules disconnected under the strongest rule set, and 360 admitted obstruction yet still guaranteed a path for those two schedules. Every returned witness was rechecked by direct enumeration. Through the implementation, enumerated independent parity success rates on 4 and 8 actions were 3/8 and 21/64, and the 16-action F256 role example gave 16/33. Aggregate 275744 structural cases. Inference unknown. EVIDENCE.sha256 digest 9ec606a862c5f368764d63b660aeb15a15fcfe90a8a04f432239017b769b8484.

Next quantify the marginal value of a positive investigation for a specified pair of schedules. Is the direct endpoint question easier than universal certification in worst case?

