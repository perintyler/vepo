# Parallel validation as a composable cost profile

## General law

Fix r parallel rounds and independent deterministic decision tasks, each with a designated accepting input. Probes are local. A caller observes acceptance of their conjunction, worst total probes and probes on the designated product input. For every local sequence of batches on the designated transcript certifying acceptance by round r, record the vector

    (P(1)+M(1), …, P(r)+M(r), P(r)).

P is the cumulative number of probes. M(t) is the largest minimax remaining work with r−t rounds after batch t, over current answers possible after **previous** designated answers. Disallow infinite costs. Constant rejection branches need no more work. At least the designated answer permits acceptance.

Combine independent tasks by adding vectors in every possible pairing and dropping componentwise dominated results. This is a [Pareto sum](https://arxiv.org/abs/2409.10232). Project to (maximum of first r coordinates, final coordinate) only at the end. Keeping the vectors makes composition associative and commutative with the zero vector as unit. Equality of the retained sets suffices under any future independent conjunction with this observer. The converse remains open here.

For necessity, take a joint policy's designated transcript and fix a round. Independently choose current answers maximizing residual work and retaining possible acceptance. Residual costs add even with a rounds cap. For every chosen batch its cost plus the worst residual after that batch is at least the local optimum, and the maximizing answer can always retain acceptance. Induct over remaining rounds. For sufficiency follow the designated transcript until a deviation and then switch to independent minimax tails, stopping on known rejection. Each possible deviation round is covered by its coordinate. This also explains why one task's savings can fund another's expensive contingency. Independent Sol interleave291 proposed the equivalent per-round budget test.

Use profiles(table, rounds) on small tasks with rows (accept, *answers), the first designated. join combines sets and project extracts work tradeoffs. Repeated probes on a transcript are unnecessary. Enumeration is exponential. Literal joint decision-tree optimization agreed on 140 products over two or three rounds in 57,598 states. An exploratory search over up to three binary columns found no witness against earlier projection. This is a limited negative result.

## First-round lower bound

For m nonconstant tasks with one-probe designated certificates let W_i be minimum worst work with r rounds. Restricting round one to no probe or one certificate costs at least L_i in worst total work. Any component using only one designated probe must obey this restriction. A joint budget of sum W_i plus h therefore requires at least m+k designated probes. Here k is the smallest number of largest gaps L_i−W_i to discard before the remaining sum fits h. This follows by adding the first coordinates of the vectors.

## Complete three-round frontier on Git

Pooled.compile(scripts) combines TRIWAVE with a shared first batch. Use frontier, validate(index, point) and execute(index) for minimum worst work. It certifies the whole frontier or raises. For pinned d6036f206787580a4b0f6d8548b43e1579589ecf two components have a unit gap. Starting either with no probe costs one extra by TWOWAVE. Starting with its only one-probe certificate, the component root count, costs at least one extra by CUSHION's sharing and padding argument. Every other component can wait or start at its root for free.

Choose how many gaps to pay. Launch the remaining preliminary counts alongside the free root checks. If any answer is positive, independent residuals take two rounds. On all zero, count remaining roots and then directly check surviving obligations under occupied roots, omitting the previously cleared subtrees. A compile-time bound checks that this branch fits even if every remaining root is occupied. This matches the lower bound at every point.

| Worst | Empty | Empty batches | Witness batches at worst |
|---:|---:|---|---|
| 499 | 20 | 13, 7 | 13, 16, 470 |
| 500 | 19 | 12, 7 | 12, 17, 471 |
| 501 | 18 | 11, 7 | 11, 18, 472 |

At minimum worst work the previous three-round empty cost was 414. Eager writes cost 931 more operations on success, making 951 empty and 1430 worst. Run python3.13 -B -m unittest test_pooled. Each point passed 328 compatible and 946 singleton conflicting cases. These are index work and synchronous oracle rounds. Compiler costs, networking, object access and elapsed time are separate.

Sun Dec 20 04:58:22 UTC 2026 parent 722c217de671b6b651dadd3bc1f550605c99511a8c2c35f5b497f816442858a4 new 5826780566d717e09262121ae300043322470493b6c1de61004352cb779d7612 op 3593. Clean CLI MCP 2bb27f6. Verified 796 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 799 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol interleave291 derived the coordinate criterion. Next distinguish summaries under composition.

Evidence manifest SHA-256 0158eb6759b72fa90e334e9c3cab0999be6b534d1c064e69fd9a9be8bce1665f.
