# Proposal · one owner registration per target

Use this as a replacement for the **credential handoff only** at tracker T, read with code C in README.md. The short IDs here have prefix ADR6-. Numbers after a dot are Done when items. A row names one accountable ticket. References to superseded criteria identify evidence, never work to schedule.

## Dispatch

1. **Now, planning session.** Reconcile P4-38 with #1513 and P4-30 with #1523. Check their PR proofs, changed tests and current status against all acceptance items. Record the merged work as awaiting confirmation if no defect is found. Keep any missing behavior open. P4-16 #1487 still owes confirmation including its owner-only item 5 on an isolated test instance. Do not issue another store ticket for this change.
2. **Next build candidate, bounds lane.** Reconcile P1-11 #1490 first. P1-12 is the next unmerged predecessor on the setup-file chain at C. Before claiming it, check for intervening PRs and file conflicts and verify the P1-11 dependency with planning. Use P1-12 unchanged, including all four checks, scope, two reviews and its stop for any widening. Its release reference to P1-10 is historical. Then P4-36 (also needs P4-16) → P4-33 (also needs P5-44) → P4-35. This is build order only.
3. **Owner, independent of that chain.** P0-04 and P0-19 have no ticket dependencies. The planning agent may inventory missing evidence. Only the owner supplies the trial and isolated-host records. Pause P4-26 on P0-04, including its separate Space Command evidence. Pause P4-39 on P4-26, P4-35 and P4-38. Pause P7-32 on its full graph and external conditions. No live work is authorized here.

Only planning changes tickets. Keep every active ID, exact dependencies in both places, lane, labels, branch, footprint, budget, review, run and stop rule except the explicit text changes below. No new production file under implied scope. Stop on a scope gap. Retain P4-02, P4-11, P4-16, P4-19, P4-20, P4-30 and P4-38 as merged inputs, subject to confirmation. Route findings through the PR's For the plan section. If a merged implementation needs a change, use the next free follow-up ID dependent on the original and a dated pointer in the original. Never rewrite a merged ticket.

## Replace stale instructions

* Retire P4-14, P4-15, P5-17 and P5-32 as actions. Keep their files and supersession markers. Replace their misleading Not started display with Superseded by P7-32. Suppress old wave or status notes that send work to those IDs. The same evidence can satisfy several checks.
* For still-unmerged P4-23, P4-26, P4-33 through P4-37 and P4-39, replace old staging, flip and deployment references in Deliver, Run, New behaviour and status notes with the assignments below. In P4-23.12 keep ordinary restart in its PR and assign privileged reboot to P7-32.2b after registration. In P4-37 delete the prior live prerequisite and pairing fallback sentences. Keep both current tests. Off-default behavior in earlier build tests applies at their PR boundary only. P4-37 supplies the final shared default. P7-32 alone owns release evidence.
* In P7-32 replace the imports for 2b, the credential-related parts of 2c and 2f, and 4b with the following rows. Use them in place of importing whole retired instructions. Preserve every other item, including 1, 2a, the rest of 2c–f, 3, 4a and 4c–f, 5, 6 and its stop conditions. Keep the single release issue and candidate, two reviews, Mac and system-pass requirements. The staging-and-live agent coordinates. Every privileged paste belongs to the owner with one command per owner-action issue. The planning session records the result.

## Acceptance and ownership

Key | Ticket | Disposition | Required proof or rule
--- | --- | --- | ---
trial | P0-04 | owner | Keep items 1–5 including 2b and the drift log. Name the build, record each used flow, its result and evidence, mark unused flows explicitly, link project hardware coverage. Virtual evidence proves protocol only. A failed flow goes to the owner. Require every used flow settled before release.
host | P0-19 | owner | Keep 1–3. Record the isolated VM or separate machine, OS, clean doctor output, old home disposition and drift log. No shared state. Keep test and real modes on separate OS installations.
count | P4-16 | verify | Keep 1–6 including owner-run recovery evidence. Status, ordinary removal and gate share one count of usable physical devices. Two usable on one device plus a pending one elsewhere count as one. Keep recovery separate.
pair | P4-38 | verify | #1513 items 1 and 5. One fresh setup admits two distinct physical devices immediately without clock advance. Reject same device, third in run and preexisting registration. Test pair uses this path without recovery.
later | P4-38 | verify | Items 2–4. Later additions need step-up and wait exactly 24 hours on real installs. Only the test marker permits minutes. Keep event and list time, immediate pending veto by usable step-up even with one usable device, refusal of pending approvers and removal event. Link P4-20 unread notification evidence.
installed-list | P4-34 | build | Keep 1–5 including the built CLI pending time and veto after off-terminal approval. Link P4-19 and P4-38. A double here cannot prove the owner run.
existing | P4-36 | build | Keep 1–2. Existing credentials route to recovery only. Preserve the refusal and no-change test. Fresh registration belongs to P4-39.
preflight | P4-33 | build | Keep 1–8, including release, service and mode checks and the owner's isolated dry-run evidence. A dry run cannot replace registration.
service | P4-35 | build | Keep 1–4 in the build. Item 5 remains outstanding until the same reboot evidence in P7-32.2b. Do not make the owner run a prerequisite for building its own candidate.
app | P4-26 | build | Keep 1–11 including the two linked records and platform checks. Reconcile the first-registration test with the paired setup path so the same app report requirements hold there. Escalate any scope gap.
setup | P4-39 | build | Keep 1–4. Built CLI and doubles must prove both entries and times, stopping after one and status, same-device refusal, existing-install recovery, both events, test-only minutes and real refusal with no change. Stop on missing owner sudo or unreachable second device. Prove the candidate can offer registration before ordinary sign-in, with the shared default and no manual toggle. If it cannot, stop at integration.
default | P4-37 | build | Keep 1–2. Shared default on for CLI and edge with no owner setting. Preserve refusal, message and public-route checks. No independent live prerequisite and no fallback to pairing.
stage-pass | P7-32 | hold | 2b after 2a. P5-17.1–3 and P5-32.1,2,4. Verify installed candidate version including P4-35, P4-23, P4-36 and P4-39, trusted release and service list or owner-prepared source. Record all account, job, mode, socket, group, bag tree and clean doctor checks, root and removed-helper exclusions. One owner system pass on the isolated target also supplies conversion step 1. Stop if the product does not request it.
stage-pair | P7-32 | hold | 2b in that pass. P4-14.1–5 with the prompt stops below. Link P4-23 installed proof and applicable P4-26 second build record. Require the pair rule below immediately. No second setup.
reboot | P7-32 | hold | 2b after the pair. P5-17.4, P4-35.5 and P4-23.12 share one owner reboot record per target. Without rerunning setup show both daemons answering, edge connection and socket folder owner and mode. Supersede the old before-registration ordering. This checks service health only.
signin | P7-32 | hold | 2c keeps P4-15.2,3,4,8,10. Require the full client checklist including re-enrollment, off-terminal approvals, unread events, older client and pool refusal, bag-page exclusion and installed inventory with last use and replacements. For 8 use P4-23 installed sign-in, refresh, scoped read with refused write and pool enrollment. Exclude the obsolete identity route.
conversion | P7-32 | hold | 2f retains P5-32.3,5 and all P7-07 checks required there. Link the existing step 1 pass. Keep macOS and Linux reboot, socket callers, browser and bag checks and post-conversion tools and service evidence. Use a fresh login for group membership. Retain two installs and one restore in rehearsal. Do not repeat the initial pair just to satisfy this import.
approval | P7-32 | hold | 3 after successful rehearsal. Require explicit owner yes for the same candidate commit and archive digest on the release issue, previous release, diff, all merged PRs and nonempty data declaration under R18. Keep both ADR3 completion gates, client and pool readiness and BH owner conditions. Changed candidate invalidates this proof.
live-pair | P7-32 | hold | 4b after approval and 4a only. Replace P4-15.6 timing with one owner system pass on live using that candidate. Apply the same immediate pair rule to live's own two devices before 4c. Record separately from staging.
restore | P7-32 | hold | Retire P4-15.1 pairing rollback, P4-15.5 interim service split and P4-15.9 prior live dependency. Carry the merged default proof into 3, P4-15.7 date into 6 and the file move into 2a and 4a. If rehearsal fails restore, fix and repeat from 2a. On live before step 9 move files back and reinstall the prior release. From step 9 use whole-set restore per P7-02b while available. Preserve step 18's accepted-use gate and end of rollback.

**Pair rule for 2b and 4b.** Require two immediately usable credentials on two owner-confirmed physical devices in that single run. The shared usable-device count must be at least two and both registrations must be fresh in this run. Attach names only from the immediate passkey list and a separate owner attestation of distinct devices, readiness, target and candidate. Never paste credential material. One entry, a pending second, two labels on one device, recovery, simulated credentials or another target's evidence cannot satisfy this check. Stop and apply the failure rule. Never substitute a later registration for proof of the fresh pair.

Preserve P4-14's prompt restrictions and P4-39's stops. On a supported Mac use the linked Space Command build and owner-approved prompt. A phone needs the remote origin. Linux and a Mac without a Secure Enclave require a security key, and Linux-only means two keys. Stop on unexpected prompts or a terminal PIN outside login. Missing required evidence stays open. If the installed candidate cannot produce the list until after sign-in or its setup path is ambiguous, return to planning for resolution before accepting the rehearsal.

### Review examples

Use the following interpretation for an evidence sheet. A row describes one registration on this target. Device labels are synthetic. Set the first field to the physical device the owner attested, even where the names of the two registrations differ.

- Count by physical device after filtering to `usable` entries.
- For the immediate pair proof, require exactly two entries, both from the target's single fresh run and ready on return. Apply the count above. The count by itself also serves ordinary status, which may include later registrations.

Example | Device, readiness, run | Count | Immediate proof
--- | --- | --- | ---
first pair | A usable fresh / B usable fresh | 2 | yes
stopped | A usable fresh | 1 | no
same device | A usable fresh / A usable fresh | 1 | no
pending | A usable fresh / B pending later | 1 | no
misleading totals | A usable fresh / A usable later / B pending later | 1 | no
aged second | A usable fresh / B usable later | 2 | no
