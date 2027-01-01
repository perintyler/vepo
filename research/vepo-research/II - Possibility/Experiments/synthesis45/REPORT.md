# One-cut nearest-source proofs on five Vepo triples

Saved d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba on parent c63bd0f96402f44f097d2408049f20586cf653be44e3478851230d9e20bedca6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Four files in research/possibility add a bounded nearest-source solver, packed alignment, tests and SYNTHESIS.md with proof, scope and command. Guarded batch op 3155, full ID and contents confirmed via MCP, explicit Slot 23 sync and CLI byte comparison, nonexecutable files. Clean CLI 2bb27f6 matched upstream 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR73 remained 525bb7d41dd6ce97710304d7ec1aea943620d320. No tool change. A ref log call accidentally made from the experiment directory correctly returned not initialized. Repeating from the assigned Slot verified the expected parent before any update.

|Pair → target|bits|clauses|unrestricted|first cut|pins|proved optimal|residual visits|token updates|scalar columns|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|021|1390|1136|3024|12243|0|12243|52945|545756|16510633|
|604|888|863|4354|9531|290|9541|19115|402599|12260345|
|513|675|539|1617|5862|0|5862|11310|371467|9672511|
|615|833|706|1257|7512|398|7516|13053|330120|9890515|
|402|562|397|2011|4780|157|4792|8288|390463|9742493|

Every returned witness was rescored on the emitted bytes by a separate bit LCS and independently rescanned for the lexical contract. No syntax, availability or binding guarantees. One cut apiece, with alignment sweeps and verification still charged. Nominal peak planes ≤13418134 bytes. The first three matched the preregistered costs and beat exact lexical whole-file selection at 13209,20605,11225 (minorant42). All three lost against unrestricted whole-file mixing. Both additional triples also closed at the root. Shared input history, no generalization or speed claim. No alternative builds were run. The large bit counts describe domains, not avoided measurements.

## Proof and challenges

An alignment frontier through a site gives insertion/deletion costs for every target prefix. Adjacent costs differ by at most one and two threshold planes suffice. Subtract successive constrained-arm conditional excesses computed by forward and reverse alignment. The remaining minimum stays constant, leaving a pointwise additive minorant, optimized against an implication relaxation by one cut. A violated pending clause splits on one variable. Otherwise reoptimize all free choices and evaluate the witness. No strict improvement can cross a residual arc with capacity at least the incumbent minus this cut bound. Pin the necessarily selected and forbidden sites, then minimize nonnegative residual costs per excess file. If the proof is still open branch on a free priced bit from an excess file. With no such bit, all those excesses are already exact. The frontier and incumbent give a valid interval on node exhaustion.

Fresh Sol partial_review flagged double-counting ancestor bounds, threshold changes and losing a popped node on early exit. We use the current cut value when adding excess, recompute pins after witness updates and stop only at completed node boundaries. Hard work caps raise separately. The algorithm may still branch exponentially. Two sites P or PA and Q or AQ against PAQ under equality already have positive legal minimum with zero unary prices. The prior methods are [sequence-to-graph alignment](https://pmc.ncbi.nlm.nih.gov/articles/PMC6761980/), [cost projection](https://www.ijcai.org/Proceedings/09/Papers/099.pdf), [closure](https://publications.polymtl.ca/6083/1/EP-R-75-60_Picard.pdf) and [graph cut min-marginals](https://radar.brookes.ac.uk/radar/file/99ce2936-544b-b4a3-9438-8451ab4045ff/1/torr2008measuring.pdf). This is a specialized integration and empirical certificate result, no priority claim.

## Replay and limits

CPython 3.13.12. From Slot run bash "$E/replay.sh" with E the synthesis45 folder and optional obligations11 and search14 cache directories. Commands run separately, shell syntax checked. Evidence ebfa27816383e15ee5dc0b8d3e640817bd35c8f684b067a410452d85373216bb. Direct unittest discovery passed 47 tests including seven new cases and suites with seeds 4501 and 4502, 160 random menu systems and 50 lexical maps. The scoped configured check passed formatting only for four paths with host Cargo.lock warning, no Rust or Clippy coverage. Earlier unscoped Rust lease failures remain outside this result. Git triples in table order

    6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543 d6a66552d3a40af452bba197cec284890bd8ccb9
    ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857
    53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 1837df17cdfa2d216028bc45863d659facb10549

Next ask whether the actual compiler can realize NP-hard objectives despite these five successes, including when all clauses are mere equalities.
