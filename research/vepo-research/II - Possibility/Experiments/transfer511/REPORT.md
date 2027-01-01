# Exact joint-workload comparison favors the older selector on probes

Private 7cca7ec3e78a880f8036fa0572aa988069b1b680f8a8ab362230e221493f7b18. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From the assigned Slot on this revision, set E here and run bash "$E/replay.sh". Uses local Vepo projection and verified grammar archives. Verified replay. Uses the file index regenerated at joint509 (identical engine500 hash), bundle510 and the uniform joint profile. Count query byte probes only.

|Selector|Expected probes|Immutable arrays|Mutable state|
|---|---:|---:|---:|
|engine500|3850589361631/16777216|146234|3204|
|bundle510 at 27|235192571/1024|75408|20|
|bundle510 at 0|235302427/1024|same|same|

Despite newer-only training, engine500's first position adapts to the whole dictionary and wins by 2805721633/16777216, about 167.23 probes versus the strongest restricted policy. Its worst file toggle applies 449 signed score updates. The restricted selector simply flips a bit. This is a space, update and query-probe trade. No runtime measurement. The stated difference against budget 27 is within 200, versus zero it exceeds 200.

For each length, take the exact menu and first-position scores used at runtime. For a candidate j require every competing cost minus this cost to be positive, with one added for later competitors to encode integer ties. Expand those score polynomials in complemented variables. Recursively restrict by variable incidence until each inequality holds by interval bounds or one fails. Leaves across all positions partition the cube by uniqueness. Empty dictionaries give zero realized cost regardless of position. 317964 recursion nodes, 72190 accepting cubes across all lengths. Verified full measure, old and new active corners against direct cost with outside counts marginalized, and pointwise unique labels in the tiny tests.

Separate the mandatory 3293527/16 expected probes analytically as in train505. For each position and compatible first-byte group compute the residual cost on negatives by executing the fixed newer-profile continuation, including ascending fallback for unseen queries. Multiply the table by affine workload counts, averaging flags outside the length's membership support. Internally expand both factors in the [Fourier basis](https://arxiv.org/abs/2105.10386) on fair bits. Products combine by symmetric difference. A winner cube retains exactly the terms supported on its fixed coordinates and signs them by parity. This handles Sol's X times (1+X) correlation trap.

Initial explicit scans exceeded 40M at length six. The amendment packs incidence across coefficient indices. OR incidence of free bits to discard unsupported terms. XOR incidence of set bits into coefficient signs. Intersect both signs with each magnitude bitplane and sum signed population counts. Largest packed width 8254. 26709 stored coefficients, 1048682 transform charges, 853754 bitwise inclusion and sign charges and 2151478 population counts. These are variable width operations. Both implementations agree with direct enumeration on 4800 tiny masks. Next determine whether compiling only the winner labels can eliminate incremental score maintenance without losing the earlier probe advantage.

Evidence 49aa316a5af6f8b64670915ee070a22003bc9e70e28a8ed7cec4b77e634a8400.
