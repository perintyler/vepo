# Two addresses at minimum dictionary size, synthesized from source

Choose whole Rust files independently between two pinned endpoints under crates, treating absent as empty. Look up a function spelling by recording per-file bags of function bytes, retaining duplicates and absences. Follow the terminal spelling of recognized calls transitively. Recovery and name collisions are included. These are syntax traces only. Each query asks for all starting spellings. A dictionary is a set of complete source masks that can serve every lookup on every query, with an individual matching entry per spelling. First minimize dictionary size, then the maximum number of distinct entries used to serve one query.

|Pair|Bits|Minimum entries|Earlier fixed router|New optimum|
|---|---:|---:|---:|---:|
|402|46|377957122048|7|2|
|513|56|318583494148096|10|2|
|604|80|78446527034305353351168|12|2|
|615|73|815715053746721390592|10|2|

The older exact maxima are from navigate105. On 402,604,615 its dictionaries require at least three even with arbitrary routing (forced107). On 513 better routing alone also attains two (joint108). On 021 the synthesis search abstains. A separate deficit proof in portable100 shows that one representative per main trace cannot suffice there. No timing, compilation or execution conclusions follow.

## Proof

A spelling reveals fixed file bits, with call edges constant or guarded by literals of revealed bits. Equal observed bags determine outgoing calls, checked per file. Each adaptive trace fixes exactly its revealed bits, by replay. Propagate guarded reach as reduced Boolean diagrams. A main trace revealing w bits has uniform probability 2^(-w). Thus the mean of 2^w counts traces. At least one dictionary entry per main trace is necessary. Intersect implications from each set digit to its read predicate to obtain one zero-filled label per main trace. Rank and decode by diagram suffix counts. For each file propagate the complement of its main-read predicate backwards from names revealing it. For every root this gives the condition for an exception, a read outside main. These methods adapt [knowledge compilation](https://arxiv.org/abs/1106.1819) to [coverage](https://arxiv.org/abs/1901.05386) with row-dependent projections.

Search digits always read by main and unreachable even without edge guards from any potentially exceptional root. Try no switch or one such digit forced to one. Require that main only gains reads. Donors come from the other hidden digits outside the support of the new main-read predicates. A residual exception is one still active after switching. For each residual digit, ask whether a root can need it while having another original exception. If so allocate an individual donor unless every such pairing implies the original switch off and target digit one. All remaining residual digits share a single donor.

Retain main's read bits. Fill individual outputs from their donors. Fill shared outputs from the common donor except that with switch off they are all zero. All unassigned unread bits default to zero. Take the main representative of the original source. A miss in a root occurs exactly when one of its exceptions disagrees with the fill. For the second address set the switch, set individual donors to targets and set the shared donor to one if switching from zero, otherwise flip it. Take the resulting main representative.

A missed root cannot see these adjustments. Its adaptive trace stays fixed. As stressed by Sol synth111, retaining newly observed digits is essential. The representative preserves all main reads and the individual corrections match their targets. With switch originally zero, any paired shared requirement is one by implication and a singleton must have disagreed with the original zero. With switch already on or absent, shared requirements on missed roots are singletons needing the opposite bit. Hence all roots can be served by these two addresses. Requiring only one forces the union of local read masks to match, since every spelling starts a lookup. This needs the full product on all four successes, strictly larger than the minimum.

## Replay and work

Private 47e5dd96b54a3d92947a6ecb597840dc2498b267b0995fe217a8bc457dec7d5e guarded from 69ecd2b1b324aaa681e0ab85b71843987b09b85fa6fd8285f4407db5ad69f750 on Git d6036f206787580a4b0f6d8548b43e1579589ecf, op 3242. An earlier missing-file guard protected the unrelated SYNTHESIS.md. Verified unchanged log before renaming. All five new paths checked via full-ID MCP reads, named Slot sync, ref log, CLI and nonexecutable disk bytes. CLI and MCP clean 2bb27f6, upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR73 525bb7d41dd6ce97710304d7ec1aea943620d320.

From Slot python3.13 -B research/possibility/pair_synthesis.py --all with cc and trusted pinned parser dependencies cached. See research/possibility/TWO_ADDRESSES.md. Or bash "$E/replay.sh" for synth111. Stages exercised separately and wrapper syntax checked. CPython 3.13.12. Frozen graphs, two cached source trials including individual queries, and a fresh live replay. Earlier script name in cached trials, live output byte identical. No coefficients or target sizes supplied to synthesis. Six pins via 577 source commands. Across five pairs 745 parsed nonempty projections plus controls, 118 flagged, 381356 recognized calls, 10367 roots, 905 potentially exceptional, 18219 diagram nodes including terminals, 409162 graph visits including independent endpoint checks on successes, 33 switch candidates, 16 feasible and 156 paired tests. The fifth pair abstained. Different work from verification of the older five supplied dictionaries. On 240 random small graphs seed 11101 the method certified 73 and abstained on 167. Every certified graph passed exhaustive source and root checks. Wrong-polarity control rejects. 87 Python tests passed, configured scoped formatting only passed with host Cargo.lock warning. No Clippy or Rust tests in this check. Earlier unscoped nested lease failures remain separate. Evidence 6bd2f7bb828581c97440fac3a6d95c1d0fa36d2912c53af67ab456104d044b8f.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next test an operationally different goal. Given only two actually available endpoint caches, minimize novel traces during selective transfer and measure the solution space left by these guarantees.
