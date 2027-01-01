# Merging an interrupted bit stream

Let a be the base job report, a member of a finite join semilattice. Let X be a set of completed checks containing F(a), the checks forced by this job progress. Assume every such X possible and F preserves unions under joins. Join states by joining bases and taking the union of checks. The stable job projection of GRADES.md has these properties.

One fixed-length binary word must reveal the base by bit b₀ and the first i disjoint batches of check flags by bit b_i. Deadlines are nondecreasing. Earlier information is allowed. Even between deadlines, joining two equal-length prefixes from length b₀ onward must reproduce the raw prefix of the joined state, with no extra access to either sender.

**Exact test.** Let u_a(i) be the number of flags through stage i not forced at a, with u_a(0)=0. Such an encoding exists exactly when

    Σ_a max_i 2^(u_a(i) − b_i) ≤ 1.

The same test holds if no merges are required. This uses the single-channel Kraft condition, discussed for example in [Yin et al.](https://arxiv.org/abs/1904.12112). The extra step here is to pack many staged descriptions into one word while respecting progressive merges.

Suppose N_a distinct length-b₀ prefixes represent base a. They are disjoint across bases. Their extensions must distinguish all due assignments, so N_a times 2^(b_i−b₀) is at least 2^u_a(i) for every i. Take the maximum and sum. This proves necessity even if early prefixes carry redundant information.

Assign prefix-free base headers of lengths c_a = min_i(b_i−u_a(i)). The test is precisely Kraft's inequality. These lengths are nonnegative and no greater than b₀. Place each free flag in its latest slot, scanning flags backwards in global deadline order with a common tie break. The j-th free flag in ascending order occupies

    min over k ≥ j of (deadline of k − (k−j)).

Every k-th deadline is at least c_a+k, hence no flag overlaps the header. Use zero padding. At the joined base the list of free flags is a subsequence of each input's list. Deletions can only move surviving slots later by this formula. Thus every free flag visible in the output prefix was visible in both input prefixes. The header determines the base. Decode each prefix, setting unseen flags to zero, join and re-encode at that length. The resulting bits are exact. This gives associative, commutative, idempotent joins on the valid words at each length.

For K deadlines with b_i equal to the minimum separate widths, the left side is at most K by summing over stages instead of taking maxima. Adding ceil(log₂ K) common bits always suffices. streams.overhead computes the exact least common increase by integer arithmetic. If early prefixes must be identical for all states agreeing on the due information, the base cannot have multiple headers or reveal extra flags. With an empty-progress state forcing no flags, each batch then needs its full size in additional bits after the previous deadline.

## Evidence

Run python3.13 -B -m unittest test_streams. Tested 652 small deadline profiles against recursive prefix-tree packing, including 6,989 direct word assignments on tiny instances. All 164,394 raw partial merges checked gave exactly the joined prefixes.

Use the GRADES precheck order at d6036f206787580a4b0f6d8548b43e1579589ecf. The immutable shared dictionary has 6,832 base states, 432 flags. Separately optimal widths for each stage include the required base. Compare the eight requested stages and the denser schedule requiring a new flag at every stage.

| stages including base | minimum uniform extra bits | base deadline | last deadline | raw merges checked |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 2 | 15 | 436 | 1,266 |
| 433 | 2 | 15 | 436 | 1,266 |

Tested base decode on all base states and every length on three seeded pairs per schedule. Forbidding any early disclosure needs at least 13+432=445 bits at the end. The 436-bit result permits early flags and relaxes intermediate deadlines. It is optimal for the uniform additive overhead objective. It does not minimize last length under arbitrary intermediate deadlines. The implementation scans the flag schedule to decode and assumes an agreed dictionary, verified base join operation and ordered reliable bits. No loss correction, access isolation or network speedup is claimed.

Sat Dec 19 22:47:59 UTC 2026 parent 686f4e2d779dafc046c3fbac18e3b06a89a9324745e894468aa199d51ced0379 new fd950444a8a0d016bd092fbf528102f482690a0d9a6ffe498767a097654a1386 op 3427. Clean CLI MCP 2bb27f6. Verified 490 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 508 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol streams_review confirmed exact Kraft and deletion argument for every raw prefix. Next classify independent bounded-state merge operators.

Evidence manifest SHA-256 29fdfc268dc1db2f40af359847538ca8a1592e9994571b8d1659dd92810aa30d.
