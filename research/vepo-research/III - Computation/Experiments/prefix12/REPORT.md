# Validate the syntax certificate on the acquisition index

Private child vfr-1219-computation-prefix12 fb3b40e3f9634ada181b39f6e5279076bc4253696f30b4d7ad9880cd45d27573 op 3058 from trace11 4459c610c7222979fe2a5fca59fb530f211d329af6dc694b47fa52d4d417acc9. In an ordinary 64-target saved-input fixture, reusing the radix witness of existing binding reduced further syntax validation from 68922 source probes to 315 source probes and 120 tests of stored branch bytes. The same one native parse sufficed. Binding still probed 68550 incoming and 68421 retained bytes. The gain is conditional on that index already being built. A digest-first alternative challenges the combined cost.

## Proof and limits

Fix an authenticated compressed prefix tree over immutable strings of common length. Each node stores an endpoint depth and incoming branch literal where applicable. Each edge's remaining range is a promise of equality among all descendants. One anchor path is known accepted by a product of offset masks. Only asked leaves require a membership answer. Walk from the leaf to the first node with a cached prefix answer, then process new nodes forward. A literal or unknown range failure rejects all descendants. An unknown range can be checked on the currently demanded leaf because the range bytes agree across descendants. By induction on newly visited nodes every positive and negative prefix verdict is correct.

Use two independent caches indexed by endpoint. One checks only the literal constraints, then the other only unlabeled ranges. This order can reject without touching an earlier long range. For anchor 0 a^512 0 and alternatives 1 a^512 1 and 1 a^512 2, admit both initial digits and require final zero. The two rejecting final literals are available in the topology. A left-to-right prefix verifier read the 512-byte shared range once. The native two-stage test needed zero such reads and three literal tests. If the observer needs a first mismatching byte, this early rejection may not identify it. Here a miss just invokes the ordinary parser.

For q demands, E reached edges and S visited positions, walks cost O(q+E+S) after preparation. Each node is first evaluated at most once per stage. On all-accepted demands the number of additional source probes is at most the number of distinct demanded unlabeled edge positions outside the anchor. It is tight when each counted position can be changed to a rejected byte on every descendant without disturbing the supplied topology, anchor, other evidence or domain. Otherwise an unseen change would flip a demanded verdict and leave exactly the same transcript. Distinct positions have disjoint source locations. With a known product domain universal masks can be skipped. This lower bound need not hold with correlated inputs, usable digest metadata or a weaker output than mask membership.

Sol's independent challenge distinguishes this source bound from predicate cost. In an arbitrary membership-oracle model an all-accepting transcript requires only the distinct (offset,byte) entries outside the anchor's entries. Flipping any one such answer proves necessity in that model. Caching each pair suffices. For a0 then b0 only the first byte requires a new membership query even though the second may need reading. A directly accessible 128-bit mask makes this secondary cache unattractive here. Native code evaluates masks directly. The theorem and counterexample are candidates for Lean.

## Implementation and results

Session::run_go_prefix preserves ordinary independent target binding, transactional rollback, exact coalescing and demand. It attaches a slot to the bound parse, derives parent links and leaf handles from committed flat witnesses only, and seeds an anchor in the existing per-request critical section. Unindexed or draft values use direct mask validation. Source values, modes, paths and digests are never replaced by a prefix. A missed mask triggers normal parsing. The same locked Go grammar, NUL-free ASCII, fixed length and line map, parser availability, no old tree and logger conditions as trace11 apply. No claim of equality of raw trees. The first eligible anchor may depend on worker order.

Native remote counts follow. The final column counts actual calls under either trace policy. The full-scan column is the previous trace arm, which short-circuits on misses. Stored bytes means characters compared in earlier binding against retained witnesses.

|fixture|binding fresh|binding stored|full scan|new source|literals|calls|
|---|---:|---:|---:|---:|---:|---:|
|identifier near end|68550|68421|68922|315|120|1|
|malformed suffix|68550|68421|69678|1071|120|1|
|new LF positions|68550|68421|68985|378|120|64|
|alternating|67476|67316|68985|1452|120|1|
|early|888|759|68292|67347|120|1|
|mixed|5489|5486|1094|5|1|2|
|abandoned|0|0|0|0|0|0|

Exact and global policies each needed 64 calls for each of the first five families, three on mixed and zero abandoned. All cold and warm wire comparisons passed. Each large case retains 127 nodes for 64 leaves, with 5592 bytes of logical edge and slot array payload, another path vector up to six observed entries, and a slot field on every Parse. Capacity, allocator overhead, hash maps, synchronization, session copies and actual parsing cost are extra. Even an all-warm run builds that index. For the clean late edits there were seven seeded nodes, 120 literal nodes, 120 span nodes, a 17504-byte mask and 3073 callbacks. The 64 files remained 70016 bytes in the session. Every successful fixture of 64 also had 128 Git object acquisition attempts and two Git hashes in a paired independent bind with and without metadata capture. The mixed case made twelve attempts and all-abandoned six. The Git counters exclude CAS. Freezing counts and byte probes matched across the ordinary, cold and warm binding arms.

For 2^k suffix choices after a long common prefix of length M with a constant trailer, the initial anchor covers the common path. Beyond it the remaining full binary tree and leaf trailers require O(2^k) additional positions versus Θ(2^k(M+k)) direct probes. The binder itself pays for prefix matching. With m arrivals of n distinct length-L keys, each new insertion after the first pays d+1 fresh probes for longest overlap d and creates L−d previously unrepresented positions. Each duplicate pays L and creates none. Subtracting the anchor path, the sum of fresh binding probes plus all-hit validation positions is exactly (m−1)L+n−1. The identifier case totals 68985 before retained-byte charges. A digest-first model checks duplicates exactly and scans other new keys with (m−1)L fresh positions, paying a downstream digest for every occurrence. Here all inputs are distinct. The experiment does not establish a net win over that alternative. See balance13 for the full accounting argument.

[Leis, Kemper and Neumann](https://15721.courses.cs.cmu.edu/spring2016/papers/leis-icde2013.pdf) use path compression and lazy expansion. [Mihov and Schulz](https://dmice.ohsu.edu/bedricks/courses/cs655/pdf/readings/2004_Mihov.pdf) traverse automata with a dictionary. Here two demand caches reuse equalities from an already required acquisition layer, and the experiment limits any claim by jointly accounting for the work of building it.

## Replay

Verify SHA256SUMS then evidence.sha with shasum -a 256 -c. Run in the evidence directory with Python 3.13 and pipe failure propagation.

    python3.13 -B simulate.py | diff - first.txt
    python3.13 -B controls.py | diff - controls.txt

The Python model uses synthetic product predicates, including universal cells and oracle counters. It checked 33280 orders plus 6720 subset schedules totaling 145728 demands, and mirrored, early-failure and disjoint controls. The first so-called unary rejection actually failed at branch literals. controls.py adds real unlabeled failures. Its alternating and mirrored strings differ from the later native Go fixtures. Their counts must be kept separate.

From Slot 26 with ID set to the full guarded pin, under the allocated resource policy run

    vepo check "$ID"
    vepo run --no-capture "$ID" -- cargo test --offline --locked --lib -p vepo-project syntax:: -- --nocapture
    vepo run --no-capture "$ID" -- cargo test --offline --locked --lib -p vepo-direct source::objects -- --nocapture

Remote Rust 1.100.1 checked 116 input hashes, passed 28 syntax and three reader tests with 282 and 35 filtered, and completed project Clippy. Supervisor 57199 exited zero and private scratch was removed. No timing measurement.

Host Rust 1.93.1 configured formatting and Clippy passed. Test phase exited 101 after 98 passes and the three recurring nested lease-capture failures. The identical integration binary passed those three directly outside the parent sandbox. Separate direct unit selections passed 28 and three. The full suite remains unverified. The host check warned that its lockfile differs. Local and remote prefix replay counters agreed. In the full-scan LF control the local run used 70473 probes and 19452 range tests versus 68985 and 19451 remotely. First eligible worker selection is not ordered. Both returned 64 calls with no reuse and matched independent reports. Next test whether transferring preexisting authenticated receipts can remove a second digest pass on distinct files.

Evidence manifest SHA-256 c6e632eebbcfc5c6c4b79f3732e924b05e35734e6ab656a2b2b5706340e61db4.
