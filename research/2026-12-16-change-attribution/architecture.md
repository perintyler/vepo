# Which facts change when code changes?

[Worked history and executable queries](walkthrough.md) · [Repository observations](vepo.md) · [Primary sources](sources/README.md)

A change can mean the difference a reader sees, an operation one can apply, a particular act of applying it, or a continuing proposal under revision. Treat these as different questions. The ambiguity becomes costly when two people independently supply the same edit or when a decision changes with no edit at all.

## A common diagram

```text
                 eA (lower@1, model X@7, declares A@1)
             /---------------------------------------\
   raw -----<                                         >---- clamp
             \---------------------------------------/
                 eB (upper@1, model Y@2, declares B@1)

   [eA.out, eB.out, tests] -- eM --> PR@1 -- eS --> [impl@1, cases@1]
                                                     |             |
                                              impl@1/norm         test
                                                     |
                                                bound to behavior norm
                                                    / | \
                   requires A@1, B@1, ADR@1, contract@1 at approval
                   requires A@1, ADR@2, contract@1 after withdrawal

   reviewer -- eP --> approval of both parts, citing ADR@1 and old
   preview - - ? - -> norm      disputed scope, despite identical text
```

Upper diagram uses fragment states. The middle uses whole review artifacts. The last two rows are claims and actions scoped to versions. The branch leading to the saved preview is different from the approved pair. [history.sql](experiments/history.sql) gives concrete records. The two copies of clamp at the join have the same state ID and different input slots.

## Same questions, different answers

Each column below assumes only what it says. If the simple model is extended to store application identity, intent declarations, time and authority, it can answer the richer questions too.

| Question on the fixture | State pairs only | Named applications and ordered ports | Versioned context with time and scope | Current example form or executable obligations |
|---|---|---|---|---|
| Who made clamp for which goal? | One transition. No attribution. | Two acts. Answers require attached declarations. | Distinguishes requests, declared purposes and review. Without acts, two line links cannot associate one reason with one editor. | No historical answer. |
| What left the PR on split? | Diff the snapshots. Same bytes can have several origins. | Exact selections if the part mappings were recorded. | Can group by purpose or identify unassigned parts, provided selectors were updated. | Can ask whether each view is independently sufficient, if buildable. |
| What did approval cover? | No decision state. | Approval event can specify the pair. | Exact pair, cited evidence and contemporary note, including later corrections separately. | Current target answers alone lose approval history. |
| Why did the answer change at 8/9? | No code edge. | Detect policy event only if instrumented. | Council's reversal arrived late while B remained live. | Detect contradictory expectations if both supplied. Without provenance cannot route to owners. |
| Withdraw B. Undo clamp? | Raw is a known predecessor. Safety unknown. | Can invert a whole write with a preimage. That also removes the floor. | A still applies. ADR@2 forbids the upper cap. Needs revised code. | Factor the line. Floor alone meets all five cases. No attribution necessary. |
| Should preview follow? | Same bytes. Cannot tell. | A copy receipt would prove copying. Scope still unknown. | Preserve dispute and request owner binding. | Only evaluate the public contract after scope is established. |
| Did testing establish intent? | No | No | An explicit declaration evidences stated purpose. | The result constrains behavior only. |

## 1. An edit as an arrow

Pick the vertices first. A byte fragment makes moves cheap to find and conflates multiple occurrences. A symbol snapshot permits AST-level comparison but needs language, binding scope, overload and parse version. A repository tree includes adjacent callers. A complete input manifest can also include generated inputs, dependencies and runner settings. A world snapshot could include the council's decision and the reviewer's knowledge, so the ADR reversal really does become an edge. Then independent policy and source updates create many world versions. Persistent maps share storage, but reconstruction still needs the correct cross-stream cut, and simultaneous independent edits need causality or conflict rules.

A simple directed relation `edge(before,after)` loses multiplicity. A directed multigraph adds an occurrence ID. An edge labeled with the operation alone still conflates two independent uses of the same recipe on the same base. A join of three inputs drawn as three independent arrows cannot distinguish “needed all” from “any one sufficed.” Use one event ID, typed ordered ports, explicit input semantics and outcome. Ordinary set-valued hyperedges also collapse repeated equal endpoints. Encode ports as an indexed family, including both clamp slots and the separate tests role. Conjunctive participation in an event says nothing about necessity.

```sql
-- Observable fragment transitions. Projecting out event order loses information.
SELECT DISTINCT src,dst FROM attempts;
-- Independent applications sharing endpoints, retaining their actors.
SELECT src,dst,count(*),group_concat(who) FROM attempts GROUP BY src,dst;
-- Reify only joins and splits when the rest are single-input, single-output.
SELECT e.eid, p.role, p.slot, p.state FROM event e JOIN port p USING(eid)
 WHERE e.kind IN ('combine','split') ORDER BY e.eid,p.role,p.slot;
```

A recorded arrow `raw → clamp` tells us that the two states were related. An applicable recipe is a partial function `p : S ⇀ S` or a relation if there are multiple allowed results. One possible recipe requires an unambiguous public binding, exact old expression `x`, a pure integer domain, and a context where the selected min and max retain their meanings. Reject missing, ambiguous or shadowed matches and emit separate conflict records. On another base matching these conditions, it can run again, creating a fresh application and output. A syntactically clean match still needs behavioral verification.

* **Compose.** In `q ∘ p` require that p is defined on the input and q is defined on p's output. Different files are insufficient grounds for commutation when one changes the other's imports or tests.
* **Factor.** Split the expression into lower wrapper L and upper wrapper U. For pure ordered integers `U(L(x)) = L(U(x))` at these thresholds. Reorder transforms by transporting their selectors through the first edit. Two replacements both demanding literal `x` may fail to compose as written. Retaining L alone implements the surviving behavior. Deriving this factorization does not prove which wrapper either agent originally intended.
* **Invert and cancel.** A replacement with its exact preimage, postimage and unique location can be reversed on that postimage. A deletion that discards its input lacks such an inverse. Clamping values loses information even when reversing the source edit is easy. Returning to raw cancels the net byte difference but retains both events, their costs and historical reviews. Side effects such as generated state may need separate compensation.
* **Merge.** A commuting square may use residual operations `q′ ∘ p = p′ ∘ q`. If the two orders yield the same chosen state, equality says nothing about provenance. Some patches have no compatible merge under the chosen objects and maps. Preserve conflict states and diagnostic input paths. A pushout in a suitably enlarged category is a formal model for the construction. It supplies no product-specific resolution.

[Patch theory, GP 2 and Changeboxes](sources/README.md#changes-and-correspondences) motivate these distinctions. No claim that all Vepo operations obey these laws.

## 2. A change as a versioned proposal

```text
work(work_id, namespace, created_by)
revision(rev_id, work_id, recipe_version, guard, payload_digest)
revises(new_rev, old_rev, relation, optional_part_map)
application(eid, rev_id?, actor, tool_build, started, outcome)
port(eid, role, slot, artifact_version, producer_eid?, producer_slot?)
part_map(eid, output_selector, input_selector, kind, method, evidence_id)
```

One revision can have many applications. A failed application has inputs and diagnostics but may lack outputs. An observed snapshot change with unknown mechanics has an application or observation ID and no invented recipe. Recipe identity groups exact transformations under a declared equivalence relation, while a logical work ID continues by explicit declaration. Preserve distinct work IDs for independent recreations. Reapplying an identical revision can retain its recipe digest on a different base. Relifting a modified recipe requires a new revision. Rebase can keep work identity by an explicit continuation. Split creates distinct child proposals with many-to-many part maps. Supersession relates proposals without making them identical. Competing revisions can remain visible heads. A merge may create an entirely new proposal.

A named multiedge with properties, a row keyed by event ID and a reified vertex are equivalent for one input and one output if annotations, identity and allowable queries are preserved. Reifying `m` such edges introduces `m` event vertices and `2m` incident links. One direct traversal becomes two. In exchange events acquire inbound references, separate roles and partial outcomes. A general event with `k` ports uses `k` incidence records. Flattening `a` inputs and `b` outputs to `ab` arrows without a grouping key can invent attribution to every output. An index on `(state,role)` plus a key on `(eid,role,slot)` makes both directions local. Use a SQL join until fan-out or the question demands another implementation.

## 3. Durable context attaches to different subjects

```text
artifact_version(namespace, logical_id, version_id, digest?, captured_at, visibility)
selector(version_id, path, mode, byte_range, quote_digest, symbol_hint, parser)
behavior(id, owner, domain_version, oracle_version)
claim(id, subject, predicate, object_version, polarity, asserted_by, source_version,
      method_version, interpretation, score?, family, valid_interval, recorded_at)
defeat(id, target_claim, valid_interval, recorded_at, authority, reason)
observation(run_id, candidate_manifest, oracle, inputs, environment, outcome, evidence)
review(id, subject_manifest, effective_at, ledger_cut, cited_claim_ids, signer)
```

These are proposed types. The [smaller executable schema](experiments/history.sql) uses symbolic versions, a single trusted source per event, one logical clock and explicit defeats. Production should type-check subject and predicate pairs. A claim about a session, its model version, a note slice and an ADR paragraph require different targets. Use separate IDs for a proposition and each assertion of it. An RDF 1.2 reifier, an event object and a normalized claims table can express that distinction. The engine cannot infer the intended truth policy.

Store ticket links to immutable versions at approval and resolve the current version as a separate operation. Keep `cites`, `requested`, `declares`, `edited`, `copiedFrom`, `approved`, `observed` and `supportsUnder` separate. A behavior ID is a maintained handle for the obligation. Scope is itself a claim about where that behavior applies. A rewrite can rebind the handle and keep the rationale visible while requiring new evidence. Version the definition if the contract changes. For a partial ADR edit, locate the exact old paragraph, split its obligations and defeat only affected assertions. Bind new clauses to their own versions. Preserve the approval cut and historical note, including when edited later as in the toy. Prefer an explicit correction over mutating a source snapshot.

Absence can be a positive target such as “no upper cap for public overflow inputs on these five cases.” Bind to a closed search domain, negative predicate and observable result. A deletion also has a preimage and a tombstone. An empty search with incomplete index coverage is unknown. A tag can be a saved query over pinned selectors and a ledger cut, plus a separate live variant. Report its new members and missing evidence. For a multi-repo experiment freeze the collection of treatments, dependency constraints, test dataset, environment, implementation choices and outcome measure independently.

[PROV, OSLC, RDF, XTDB and archive precedents](sources/README.md#claim-identity-and-time) are close relatives. The exact cost of a bitemporal query depends on how many claims concern one subject. With ordered lookup and a target index on defeats, read just those assertions and their relevant defeats. For a hot reverse query cache `(behavior, active obligations, evidence keys)` at a ledger watermark. Invalidate through reverse edges when a decision changes. Keep counts or explicit support sets for alternative grounds, recompute affected negations and never assume recursive support is valid just because a cycle remains. Materialize periodically if log replay grows expensive.

## 4. Competing storage and interaction designs

| Architecture | Write burden and conflicts | Locality, portability and privacy | Where it wins or fails |
|---|---|---|---|
| Source annotation, ordinary diff and current examples | Author supplies a ticket ID by code or test and expected examples. Merge conflicts are familiar. | Read locally in source and one lookup. Travels with forks and leaks any embedded rationale. | Excellent for static invariants. Copying comments can spread the wrong scope. Deleted code and external reversals need another anchor. |
| Snapshot DAG plus sidecar matching | No editor changes. Recover exact text and plausible successors after the fact. Keep competing matches. | Index changed-line hashes and paths, then quote, syntax and neighboring references. Local diff plus candidate search. Keep excerpts private. | Low adoption cost. Ambiguous moves, identical independent origins and intermediate unsaved changes remain unresolved. |
| First-class applications with transformation receipts | Instrument writers, group joins, issue immutable revisions and handle partial publication. | Local event plus ports, lineage across h rewrites visits at least h steps without caching. Portable with exported manifest, may reveal contributor metadata. | Best for “how did this get here?” Declared intent and current validity are separate. |
| Event log with bitemporal SQL projections | Append sourced assertions and corrections from tools and humans. Preserve conflict instead of last-write-wins. | Replay costs history length without a checkpoint. Indexed joins usually need a few keys. Separate private references from portable facts. | Best for “what changed my review?” Sidecar can lag, lose events or resolve a stale version. |
| Whole-world immutable configurations | Every code, policy or evidence update advances a root over structurally shared maps. Independent branches need explicit reconciliation. | Pin one world root, lookup map paths. Cross-system cut and selective export are hard. | Excellent for reproducible experiments in a controlled system. Impractical for unenrolled external editors and mutable trackers. |
| Variational program plus contracts | Express options and dependencies before selection or synthesize a bounded set after. Contradictory contracts and invalid combinations are explicit. | Query local choices and input examples. Up to `2^d` combinations for d binary dimensions. Executable artifacts can expose implementation detail. | Best for “what still has to hold?” May produce a solution with no lineage. A poor oracle can give false confidence. |

**Recommendation.** Start with the form and an indexed sidecar. Add receipts at transformations whose missing facts caused an actual review failure. Encode small choice sets on demand. The most important semantic difference is recording independent histories of behavior, support and application. A graph database is interchangeable with a relational encoding that preserves those facts.

## 5. Which context moves?

| Transformation | What can survive | What needs review |
|---|---|---|
| Split, squash or nested edit | Preserve all source events. Explicit intervals can split or join. Intersect surviving ranges and record how inserted text was handled. | An approval on the combined result does not approve either isolated slice. Overwritten text remains historical. |
| Rebase, cherry-pick, reorder | A declared continuation or imported revision plus new application. Keep baseline and precondition outcomes. | Re-resolve selectors, references, dependencies and tests on the new base. A clean replay does not renew approval. |
| Rename, move, copy | An observed move can preserve a binding under an explicit scope rule. A recorded copy gives derivation to several occurrences. | Verify caller, namespace and ownership boundaries. Equal candidates after an unobserved move stay alternatives. Avoid forced one-to-one matching. |
| Regeneration | Preserve recipe, generator version, inputs and run record. | Map source decisions to generator inputs. Avoid attributing generated outputs to whoever last saved the file. |
| Delete, undo, resurrection | Record tombstone, preimage, compensation and any explicit restoration. | Same bytes reappearing do not revive an expired obligation or old scope. Confirm continuity and current contract. |
| Concurrent labels, note or ADR edits | Keep immutable operations with observed predecessor IDs. A remove can target only assertions it observed. | Concurrent additions survive. Present contradictory authorized answers for resolution. A clock order alone cannot choose the winner. |
| Cross-repo import | Namespaced versions, full manifest, declared mappings, minimal permitted attestations. | Verify identity mapping and local issuer trust. Identical hashes don't confer foreign approvals. Missing source may remain restricted. |

For snapshot-only recovery, hash immutable spans and signed changed lines, query an inverted index, retain all exact matches and use syntax or refactoring matches to propose additional candidates. Compute overlap by intersecting mapped input intervals and mark introduced spans separately. Parsing a file, locating a quote and hashing changes all cost work proportional to bytes scanned in the ordinary case. Repeated identical snippets can produce quadratic cross-products of candidates across versions. Bound the search, summarize omitted candidates, and abstain if uniqueness is unsupported. Scores rank possible destinations, they do not authorize transport of intent.

## 6. Support, causation and confidence

For the cap, let `b` denote active B and `d` active ADR@1. Support for the original upper bound is `b OR d`. Removing b at approval would leave d. A cap verification argument might instead require `binding AND same-input-manifest AND passing-observation`. Derivations use disjunction for alternatives and conjunction for jointly necessary premises. Keep source names and shared premise IDs. Withdrawing one ground does not erase independent support. A later counterclaim can coexist. Show supported, opposed, both or neither. Equal support counts do not resolve a dispute.

The approved implementation can be unchanged after removing either one of eA or eB if the other suffices. Under the contingency that eB is absent, removing eA can matter. That describes a particular intervention on a specified composition model. Deleting a ticket, removing an input proposal, editing a wrapper and changing a test expectation are four different interventions. A paired check holding other variables fixed can supply evidence for the wrapper's effect on the measured outcome. It cannot assign credit, recover private intent or demonstrate general necessity across alternatives.

A confidence field requires a named proposition and meaning. For the fixture claim “preview implements the public contract,” h is equality of expression bytes, s is an uncalibrated model self-report of 0.98, t quotes s and u disputes scope. Track source, family, timestamp and method. Exact equality is certain only about the specific byte comparison. An owner statement is authoritative for assigned scope under the demo policy, not proof that the program behaves correctly. A test measures a concrete outcome on a manifest. A different machine, tool version or generated input can invalidate reuse. Retain conflicting outcomes, flag flakiness or missing dependencies, and distinguish revoked source from disproved claim.

If one wants calibrated probabilities, first define the event. “An owner accepts this suggested successor within this repo and language” is testable. “The model understood why” lacks an observable label here. Collect independent adjudications including rejected and unreviewed examples sampled for follow-up. Split by repository, time and duplicate family. Report bin counts, reliability and an appropriate proper score such as Brier loss by transform type. Monitor abstention and changing base rates. Calibrate separately after method changes. Correlated summaries share a source variable. Without a validated dependence model do not multiply path confidences, combine votes or use a numerical threshold to bypass review. No calibration data was collected here. [Reasoning and uncertainty sources](sources/README.md#reasoning-and-uncertainty).

## 7. Capture and disposal

* **Before code** create a behavior question from a request version. Let it stay unanswered and unbound. During an editor selection or tool call capture exact input identity, proposed subject, actor role and any explicit purpose. A save/checkpoint sees final bytes, not the internal sequence. A ref update observes a transition. A later human can attest retrospectively, with the later recording time.
* **When writing** pair an actual edit receipt with the successful revision update using a common transaction or transactional outbox where possible. For external systems use a unique operation ID, prepare and complete records, idempotent retries and explicit gaps after crashes. An editor integration still cannot know about unobserved outside writes. An offline sidecar cannot prove which of several origin histories occurred.
* **At review** freeze the exact input manifest and ordered sources, claim-version cut, explicit citations, environment and test scope. Show uncovered diff portions including deletions and unmatched generated hunks. Present competing assignments rather than percentages of human versus AI ownership. Preserve review of the whole change alongside overlapping purpose views.
* **On export or deletion** default to opaque local handles, owner-approved summaries and minimal typed claims. Keep private turn bodies and the handle mapping separate, revocable and access-controlled. A digest of a short private prompt still permits guessing. Do not export it as anonymization. If a reference is removed mark the link unavailable, retain only independently authorized facts and recompute dependent summaries. Never infer from a redacted item that there was no reason. Immutable public logs would make erasure harder. A signed receipt authenticates its issuer and bytes under a trust policy, never the truth of all assertions.
* **Across disconnected systems** pin source watermarks and explicitly mark missing or late events. A scalar ledger tick suffices only in this synthetic single-writer case. For several writers preserve predecessor sets or per-source frontiers, distinguish concurrency from order, and explain what time and authority a view represents.

Exact unrecorded keystrokes, causal attribution among observationally identical histories, tacit motivations and future policy are outside the information available. Design the interface so that “unknown,” “restricted,” “observed,” “asserted” and “inferred” remain distinguishable all the way to the decision.
