# Five optimal trace dictionaries from six pinned Vepo revisions

A nonempty dictionary holds whole maps of source bytes. For every possible source and every function spelling, some dictionary member must have the identical recursive lookup trace from that spelling. Different spellings can reuse different members. These are the exact minima.

|Pair|Independent binary files|All roots on same anchor per query|Static linear upper|Exact minimum|
|---|---:|---:|---:|---:|
|021|151|2^148|2^123|4981996002173290583241391958147465216|
|402|46|2^46|2^39|377957122048|
|513|56|2^56|2^49|318583494148096|
|604|80|2^80|2^78|78446527034305353351168|
|615|73|2^73|2^71|815715053746721390592|

Source choices are whole endpoint files under crates ending in .rs. Empty bytes represent absence. At each name observe per-file bags of complete function bytes including multiplicity and absence. Follow call expressions by terminal spelling to closure, retaining parser recovery. The resulting observer includes collisions, methods, nested functions and cycles. It gives no binding, compilation or runtime guarantee. Histories overlap. These huge numbers are storage requirements of a particular coverage problem. Only the proofs are small. No composite source tree or anchor dictionary was constructed.

## Proof

The saved DICTIONARIES.md and code contain the full argument. Equal bags determine outgoing edges, checked on the endpoints. Each lookup locally reveals a fixed subset of bits. A deterministic trace revealing w distinct bits fixes precisely those bits by replay, so the uniform mean of 2^w counts traces. Use reduced Boolean diagrams for conditional reach, and split multisets of indicators to compute the moment. For each file propagate the complement of its main-read predicate backwards from all names revealing it. This obtains exactly the secondary exceptions without compiling the full matrix, whose direct construction exceeded the 021 cache bound. Compare [symbolic reachability](https://www.tvandijk.nl/pdf/2017spin_distributed.pdf).

Fill unread files in one representative per main trace by parities of always-read digits. Verify full row rank for the potential exceptions over primary digits invisible to the secondary, conditioning on a small control set. This permits varying those digits to supply the desired answers. The four simpler cases attain the lower bound of main alone. Compare [variable strength covering arrays](https://arxiv.org/abs/1901.05386). Here the required projections themselves depend on the row.

On 021 two conditional offsets and three exceptional roots remain. Sol portable100 stressed that rank two over three equations leaves a parity restriction. Pointwise rank tests are insufficient. The verifier checks invariance of exception predicates on the two spare bits, the complete parity restriction and its guard. On the resulting restricted cube, if a secondary omits a primary base digit one can toggle it, escaping the cube or correcting the parity while preserving that secondary. Otherwise there are six required secondary answers confined to a cell meeting four primary traces. Exactly two additional rows suffice and are necessary there, a local [Hall](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms/s1-10.37.26) deficit. Count those cells by another conditioned moment. Exactly 28560872488395614252433408 cells contribute. The 021 example refutes extrapolating one representative per main trace from four other successes.

## Replay and work

Private 741f09f6b55e58678d97dc89de4883421407960f1699ef3709d1578fc02e5837 from 0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b on Git d6036f206787580a4b0f6d8548b43e1579589ecf, guarded op 3228. Named Slot sync, ref log, full-ID MCP reads, CLI and disk bytes and modes agreed for seven new files in research/possibility. CLI and MCP clean 2bb27f6 matched main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR73 525bb7d41dd6ce97710304d7ec1aea943620d320. No tool changes.

From Slot run python3.13 -B research/possibility/dictionaries.py with trusted pinned crates already cached and cc. Or bash "$E/replay.sh" for E naming portable100 with optional obligations11 and search14 cache roots. CPython 3.13.12. Stages run separately, wrapper syntax checked. Two cached runs and a fresh CLI run reading six pins via 577 source commands gave identical outputs. Per pass 745 nonempty projections plus ten controls, 118 flagged projections, 381356 recognized calls, 10367 roots, 19349 decision diagram nodes including terminal copies, 2427914 edge visits across five pairs. Costs cover verification given certificates. Separate prior search costs and failures are preserved in whole87 through match99. This is no time comparison. 75 direct Python tests passed. Scoped configured check passed formatting only with host Cargo.lock warning, no Rust tests or Clippy. Prior unscoped nested lease failures remain separate.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Evidence ae1894cdc3b5d841ae5f090d8276a7bd29bfec0b9ae0277a05ec27a54eb3ae6d. Next turn minimal size into an addressable representation, including exact rank, unrank and routing of a query to an anchor without expanding the dictionary.
