# One bit per source can save a linear factor in total communication

Use FANOUT with directed labels and two equiprobable orders. A static source has access only to its own completed set. A causal source may also use its local completion order. Both must work on all legal prefixes, with exact decisions when current and no false approvals under independently stale incoming labels. Static labels may retract. A receiver has only its own local progress and these labels. No observed silences, timestamps or transcript.

## Construction

For m pairs of source teams use these jobs in each pair, with indices suppressed.

* A owns x, y, a, e. B owns b, c, d.
* Require x before b before a, and y before c.
* A common hub owns h after every x and w after every y. Both d and e require h.
* Each of r further teams owns one target requiring w and every x.

There are 7m+2+r jobs and 2m+1+r teams. Execute groups in these two orders, ascending index within each group.

    x h d b a y c w e targets
    x h e y c b a w d targets

**Exact price.** Let s be the number of static sources among the 2m. Even allowing the hub to be causal, minimum expected directed changes equal

    7m + r + sr/2.

One additional bit per causal source beyond its completed set suffices. In particular unrestricted static costs 7m+r+mr and all causal costs 7m+r. For m=r the ratio grows linearly in both jobs and teams, matching the order of the k−1 upper bound in FANOUT. This resolves its open general bound in the negative.

## Lower bound by crossing local histories

FANOUT forces two A to hub changes for x and y, two A to B changes for x and y, one B to A change for b, two hub to pair changes for h per pair, and one hub to each receiver for w. These channels are separate from the following charges.

Take the ideal with all x,y,a,b,c,w and nothing else. It enables every target. For any pair i remove its x,b,a. This gives a legal prefix disabling every target and preserving all other local histories by deletion. If both source labels to a particular receiver were still their initial labels at the enabling prefix, stale initial labels at the disabling prefix could duplicate the fresh view. Hence at least one differs.

If both sources are static, the A set {x,a,y} occurs in order one and the B set {c,b} in order two. At least one of their channels must differ from initial at that point. This costs at least two changes in total across the two orders. If its final label differs from initial, both paths must change. Otherwise the path visiting the different label must change twice.

If only A is causal, realize the mixed ideal with local A order x,a,y by doing x,b,a,y,c,w. If only B is causal use x,y,c,b,a,w for B order c,b. Now both relevant local observations are reproduced on the two measured histories, giving at least one change in total. The same argument cannot charge two causal sources. Matching both histories would require b before a before y before c before b. Summing disjoint channels proves the bound. It also applies to mixtures of always-correct protocols chosen independently of the schedule.

## Attainment

Use direct notices on the forced channels. To targets the hub reports w and the conjunction of w with h. They change together on both measured orders. Each target needs w and either the joint hub proof or a certificate of x from each pair. Each certificate below is a true fact, so even an older certificate is safe.

* Both static. A certifies x upon completion.
* Only A causal. A certifies x when x and y first coexist unless e is already present, in which case h is known. No B certificate.
* Only B causal. A certifies x exactly while x and y are present but a and e are absent. B certifies x at b unless d is already present. When h is absent, a implies b and its certificate.
* Both causal. A certifies x when x and y first coexist unless a or e has already occurred. B certifies x at b unless c or d has already occurred. With w and every x complete but h absent, suppression by A implies b before a before y, so c could not have preceded b. B therefore supplied the certificate.

Each causal certificate latches once. Its bit is shared across receivers. These rules are fresh-exact even on orders outside the panel. Across both measured orders each pair sends respectively two, one, one or zero extra changes per receiver. In the third case the static A certificate never activates on either measured path. The code prices ordinary prerequisite links by their actual release events and simulates the extra certificates. It does not implement a network.

## Evidence

With one pair and one target, enumerated 9,446 legal prefixes before the target, including 3,360 complete prerequisite permutations. All four memory assignments passed fresh checks and 336,967 stale combinations, even delaying the two hub facts separately. Through five pairs with r=m all assignments matched the total on 2,728 runs with 107,408 job events. For 100 pairs and 100 targets, 802 jobs, each measured order costs 10,800 static or 800 causal. Run python3.13 -B -m unittest test_crossed.

On d6036f206787580a4b0f6d8548b43e1579589ecf a necessary pattern for the A roles at one target is a direct and an incomparable indirect predecessor on a team with at least four jobs. The maximum number of qualifying teams per target was 1,2,2,2 for CHANNELS bands with 2,4,8,16 teams and 1,2,3,2 for random. This loose screen offers no evidence for a large instance in this history.

The consistent-cut viewpoint in FANOUT still describes completed sets. The improvement comes from excluding combinations of local orders by acyclicity. OBLIVIOUS separates static approvals on a single channel, and FANOUT separates static monotone labels on all channels. Here two schedules suffice even for arbitrary static labels, with all relays paid.

Sun Dec 20 00:23:22 UTC 2026 parent 2ec02a83bccdd1445c5dd75161c354a05db06a1fbec62ecfd3f45a91775ee568 new 8f541a19bf08a104f0c120415e67204ddc7285676112804a5faa715f17e23b59 op 3474. Clean CLI MCP 2bb27f6. Verified 568 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 586 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol crossed_review confirmed the mixed-ideal obstruction and causal sufficiency. Next synthesize arbitrary causal protocols from feasible histories.

Evidence manifest SHA-256 6024b93262017cb2c5aea107345c20a53ee5374a1833feec82b88930ebf25e23.
