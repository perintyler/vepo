# Exact optimal dictionaries for four unrestricted binary file products

Use every combination of whole Rust files under crates from two saved Git endpoints. Empty bytes model absence. Each query follows calls by terminal spelling to closure, observing name and per-file bags of function_item bytes including absence. Each root may match its trace to a different whole-source anchor. For every query all roots must match. The exact minimum dictionary size D(0) is the number of traces of the single spelling main on all four completed pairs.

|pair|file bits|log2 simultaneous anchors|log2 static linear upper|exact D(0)|parity outputs|
|---|---:|---:|---:|---:|---:|
|604|80|80|78|78446527034305353351168|16|
|513|56|56|49|318583494148096|13|
|615|73|73|71|815715053746721390592|13|
|402|46|46|39|377957122048|9|

The algorithm gives a compact recipe for one anchor per trace. It does not enumerate them. This is a storage objective under a precise lookup model. The still enormous dictionaries are impractical to instantiate. No type, build, runtime or test result follows. The fifth pair 021 was excluded prospectively because back89 exceeded its work caps there.

## The linear completion theorem

A deterministic bit trace fixes exactly its read bits in a full Boolean product. Choose a primary root A. Let H be a subset of bits always revealed by A. For every secondary B choose F_B inside H never revealed by B. Let E_B include every coordinate j for which there is an assignment on which B reveals j and A does not. Assign one binary linear form of H to each coordinate outside H, using zero by default. Require full row rank of the forms indexed by E_B restricted to F_B for each B.

For every A trace keep the revealed bits, filling every other bit with its form. Fix a target B trace on input x and vary only F_B. This preserves that trace. By full rank select y among these variations for which each form in E_B equals the corresponding bit of x. The row of A(y) agrees with the B trace on all bits read by A(y). For every other bit read by B, y witnesses exception membership, so the form supplies the right answer. Thus every B trace is realized. A alone gives the matching lower bound. A's read set may change as y varies, as stressed by Sol lift90.

Compare [variable strength covering arrays](https://arxiv.org/abs/1901.05386). Here the rows are indexed by an adaptive partition with differently sized subcubes. The guarantee uses a separate certificate of implication between two queries' read predicates for each coordinate. The rank condition is sufficient. Four bits with all pair queries require more than four rows despite four traces per query. Otherwise every column would have weight two and only three different columns up to complement could occur.

## Verification and costs

back89 gives exact Boolean reach predicates via reverse fixed points, moment88 proves counts by the uniform exponential moment. During construction the largest exception set contained two bits. First seeded draw (9001) certified every pair with 56,33,47,16 pivot steps. Independent synchronized decision-diagram implication checking and enumeration of all restricted spans confirmed every row condition. 300 random systems, seed 9011, gave 240 certified dictionaries totaling 6078 rows with exhaustive coverage and minimality checks. No claim on the remainder. Independent uniform extensions also imply existence when h minus maximal secondary support width w satisfies 2^(h−w) ≥ bit length of remaining trace sum. Indeed the expected hits per secondary trace equal the integral over it of 2^(primary read count), hence at least 2^(h−w). Independence bounds its miss probability by the exponential of minus that quantity. This coarse union bound certified only 402.

Private 0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 9b17f6827bf9b29ed21b049e65bfbee23fe2ece3305613590af4fd9510cc3ad0. back89 8c60b57d786b40f83237c797d47cca82e7da897b08b7fb2057defa7e44ee8d78. From Slot run bash "$E/replay.sh" for lift90. CPython 3.13.12. Stages exercised separately and wrapper syntax checked.

    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next compute only exceptions relative to the primary root and avoid all-root diagrams on 021.
