# How to use Vepo for this research

**Make the saved revision the unit of collaboration.** A worker should be able to disappear after a submission and another session should still know what changed, which exact inputs were checked, what is reusable, and what remains uncertain. Keep the trusted control plane, held fixtures, author packets and raw observations outside the candidate repository.

## What I actually did

I used Vepo intensively for revision storage, composition, syntax and publication. I underused it for discovery, live coordination and automatic checking. I often read large files via shell commands, had authors write disposable copies, imported the results myself and built custom Python orchestration. That worked for controlled experiments. It made the coordinator responsible for transfer, collision avoidance and recovery, sometimes reading a submission while its author was still writing.

The [usage audit](usage-audit.json) shows 250 study refs, 549 recorded creation/update operations and 385 distinct destination Delta IDs through the last measurement cutoff. The PR assembly brought those figures to 252, 551 and 387. These are saved ref transitions, not unique useful changes. Across the coordinator's 833 Code Mode exec records, none contained a literal Vepo MCP tool name. Three of 1,029 child exec records did, all grep, from one child. That is a proxy for interface usage. It misses indirect calls and cannot count CLI invocations inside programs. It gives no evidence that MCP is faster. The audit counted literal identifiers and common shell-wrapper markers in this study's tool invocations from 01:33:20 through 04:35:38.257 UTC on December 19, 2026, plus the project-specific ref prefix through PR assembly. Only aggregate counts are retained.

The coordinator accounted for 1,262,932 of 4,032,211 uncached input plus output tokens, about 31%. That includes integration, research and validation. It is a reason to measure coordination explicitly, not an estimate of how much can be eliminated.

| Observed result | Practice to carry forward |
|---|---|
| The original four-author verification workload used 184 Git acquisitions. Reusing authenticated trees within each input lowered it to 84. | Keep shared context immutable. Measure actual calls, unique objects and invalidations separately. Never share a successful authentication across unverified inputs. |
| [Scoped packets](vepo-study/wave5/REPORT.md) plus a simpler protocol reduced author tool calls from 78 to 21 and uncached input plus output from 166,953 to 66,653 across the compared teams. Three attempts still lost edits to a path mismatch. | Give authors the precise contract, relevant definitions, consumers, existing tests and a machine-checked output path. Neither tool choice nor context size was isolated causally. |
| In [wave 9](vepo-study/wave9/REPORT.md) both unassigned pairs duplicated work. Assigned pairs covered the topics but one pair passed no units. | Split by independently testable outputs. Budget independent falsification. Stop equating clean composition with useful progress. |
| In [wave 7](vepo-study/wave7/REPORT.md) greedy incidence scheduling chose 23 of 54 diagnostic probes, tied the observed optimum and left five incidents open. All 54 were paid for in the experiment. | Try the check shared by the most outstanding explanations first. Recompute after each result. Keep unresolved cases visible. |
| All 24 final orders agreed on 78 files. Earlier clean merges changed source when regrouped. | Preserve the original order, ancestry and repair context. Verify the chosen composition. Equal source only supports reuse for observations whose other inputs are also unchanged. |
| In [wave 10](vepo-study/wave10/REPORT.md) two distinct implementations shared an echo failure. A blind reviewer found it. | Commission different failure hypotheses before commissioning a second implementation. |
| In 20 of 23 matched comparisons, more authors added no accepted units and used more tokens. | Start with one owner on bounded tasks. Add parallel work where an output, a withheld risk or a genuine alternative has a measurable marginal value. Keep the prescribed wave 11 arms intact. |

## First five minutes

Run from an initialized Vepo repository or assigned Slot. Do not assume the default working tree contains PR #73. At handoff the Slot HEAD started with 5a6883f, main with d6036f2 and the PR with 525bb7d.

    H="$HOME/Desktop/Vepo Research Handoff - 2026-12-18"
    V="$(command -v vepo)"
    python3.13 -B "$H/preflight.py" --vepo "$V"
    git ls-remote https://github.com/perintyler/vepo.git refs/heads/main refs/pull/73/head

The read-only preflight checks the protocol, list of Python files, bytes, modes and syntax on a saved pin. It does not open hidden variants, run tests, create refs or establish execution parity. It accepts --pin with a full Delta ID. It deliberately stops on mismatch. If the original lab store is unavailable, fetch the published commit through the normal repository workflow, then create a uniquely named Delta using the fetched Git commit as base. Get its full ID from the operation log and rerun the preflight with --pin. Record that the new base differs from the original. Equal portfolio files do not prove equal environment or ancestry.

    "$V" new "$NEW_REF" --base 525bb7d41dd6ce97710304d7ec1aea943620d320
    "$V" op log --ref "$NEW_REF" -l 1 --json

Set NEW_REF to a fresh name before use. Never move existing work to make an example run. If the PR moved, keep the study pin fixed and test transfer to the newer source separately.

### Choose the binary deliberately

On this Mac the CLI on PATH reported 0.1.0 (6a67586, dirty). It lacked syntax --stream, mcp --integrate, mcp --listen and compute batch. The prior study executable at ~/.cache/vepo-investigations/three.psur2dmR/union advertised all four and identified its build as unknown. Its observed SHA-256 was b4ed5c576e3c01d0772cc3db779200cbbff32f18e7f4e55c0ca322f17bc72e91. The executable is local and outside this bundle. Verify provenance before using it. For new work prefer an identifiable trusted build from the selected revision. Record its digest, actual capabilities, OS, interpreter and dependencies. The running MCP service can differ from both binaries. Inspect its tool schema. A help flag is no guarantee that a backend works.

## Daily workflow

1. **Discover on the pin.** Use vepo_context with delta, path, symbol and a small max_refs. I verified it found plan in research/portfolio/planner.py on the combined pin. A common name also returned unrelated prose. Narrow with vepo_grep, vepo_find_symbol, vepo_find_files and vepo_read. Check the returned ID. Prefer the CLI equivalents when MCP is unavailable or many requests can be batched. Use ordinary filesystem reads for untracked scratch data. Avoid dumping entire files and logs into model context.
2. **Assign one writable ref per contribution.** Fork the exact parent. Record the actor, task, starting pin, accepted paths, contract and budget. Outside blind studies, use vepo draft start, draft read, token-guarded draft edit, draft fork and draft publish to try related variants privately. Share a checkpoint before diverging. Draft tokens are private mutable-state guards. Publish a saved Delta for cross-agent checking. Preserve the draft until the saved bytes have been checked.
3. **Edit atomically.** Use vepo_batch_edit with an explicit delta name, expected_delta_id and edits. Use per-file expected_digest from pinned syntax for supported files, or the literal <missing> for a new path. Use vepo_splice for disjoint edits expressed in coordinates from a single read. Reject overlapping changes. The [context editor](vepo-study/wave6/final/README.md) can bind Python excerpts to complete files and plan one guarded batch. [Reviewed observations](vepo-study/wave8/notes/OBSERVATIONS.md) can warn about a repeated error only when the evidence still matches. Do not prime blind trial authors with those warnings.
4. **Verify the saved result.** Re-read the new full ID and confirm paths, modes and contents. Inspect vepo diff and use pinned syntax on supported paths. Parse errors and unavailable inputs are separate outcomes. Syntax cannot validate shell behavior or semantic compatibility. When supported, send JSON Lines to syntax --stream with paths and deltas, verify every response and account for repeated work. Follow with focused execution, independent tests and vepo check. Record what the selector actually ran. A formatting-only pass is insufficient.
5. **Compose continuously.** Compose the ordered full IDs as soon as completed inputs arrive. Use unique result refs. Keep alternatives separate when they edit the same interface. A source conflict, a test failure and missing evidence require different responses. Route a minimal reproducer and the exact input IDs to the repair owner. Preserve the failing combination and create a child repair. Under a one-attempt protocol withhold feedback until scoring is frozen.
6. **Recover before retrying.** On a timeout poll the same live handle. If transport failed after a write, inspect the ref log and saved bytes before issuing another edit. On STALE_READ, re-read, re-evaluate and replan. Never silently replay an edit at a moved head. Use vepo op log --ref, fork a recovery ref from a known ID, or use vepo undo with an explicit operation ID after checking ownership and descendants. Avoid force and broad cleanup. Capture diagnostic log IDs and use vepo logs for bounded retrieval.
7. **Publish only when authorized.** Verify the exact head before export. In a Slot use vepo export with the correct branch. Never commit, push directly, create worktrees or switch to the primary checkout. PR #73 already exists. Resume research separately from publishing or merging it.

### CLI building blocks

Set V to the chosen executable. PIN, SAVED, OTHER and COMBINED denote immutable IDs. AUTHOR and RESULT are unique names. These are separate examples for the appropriate stage, not a script to run end to end.

    "$V" grep "$PIN" 'def plan\(' research/portfolio
    "$V" read "$PIN" research/portfolio/planner.py --json
    "$V" fork "$PIN" "$AUTHOR"
    "$V" edit "$AUTHOR" --expected-delta-id "$PIN" --batch "$BATCH_JSON"
    "$V" op log --ref "$AUTHOR" -l 1 --json
    "$V" diff "$SAVED" --stat
    "$V" syntax --json --delta "$SAVED" research/portfolio/planner.py
    "$V" compose "$SAVED" "$OTHER" --as "$RESULT" --fail-on-conflict
    "$V" op log --ref "$RESULT" -l 1 --json
    "$V" run --no-capture "$COMBINED" -- python3.13 -B -m unittest discover -s research/portfolio
    "$V" check "$COMBINED"

Use a JSON array of edits, each with path, content and expected_digest. Verify the actual test discovery count and the presence of newly added tests. --no-capture discards source writes from the run. Private checkout isolation is not a security boundary. Execute only reviewed, trusted fixtures in an appropriate disposable environment.

## Where to push harder

**Make integration a continuous service.** The [PR's integration guide](https://github.com/perintyler/vepo/blob/525bb7d41dd6ce97710304d7ec1aea943620d320/examples/integration/README.md) describes a trusted plan outside the repo and one shared MCP checker. One ref per group participates. Members of a group are alternatives. Two parser implementations × two consumers × one independent acceptance suite give four candidate combinations. Changing one parser should invalidate two. Measure whether it does. A single plan permits at most 16 combinations. Keep target_ref pinned to a verified local Git target compatible with the chosen base. An implicit rebase onto a moving main would invalidate a frozen study.

Start a capable server with mcp --integrate and an absolute trusted plan. For separate trusted clients on a supported unbound Unix repository use --listen with a private socket and keep owner stdin open. Connect the clients to that server. A normal MCP session does not gain these features by starting a different process. Trigger with explicit participating reads or guarded edits. Inspect integration.candidates, ordered input IDs, target, profile, build ID and verdict. Wait for outstanding work with vepo_status and wait_for_integration where supported. A newer result may supersede an old one. Persist useful candidates under fresh refs. Never give blind authors a connection that leaks feedback. Use coordinator-only integration after submissions are sealed.

**Treat failure as a search problem.** Use compare --cross-test for competing implementations with separable tests, verify --mode counterfactual for a proposed causal explanation, and experiment --budget for a small uncertain interaction region. For experiment use a trusted wrapper that maps pass to exit 0, a real assertion failure to 1 and uncertainty to a different exit. Missing tools, unavailable inputs or backend refusal stay unknown. Try higher-order interactions and passing supersets. Queue provides a useful comparison policy. No diagnostic pass authorizes landing. The [diagnosis scheduler](vepo-study/wave7/final/README.md) can choose the next shared probe. The [planner](vepo-study/wave9/final/README.md) can count shared costs and benefits once when scopes are justified. Test the predictions against actual compositions.

**Make a new author pay only for new computation.** On a supported machine, prototype a [shared compute plan](https://github.com/perintyler/vepo/blob/525bb7d41dd6ce97710304d7ec1aea943620d320/docs/SHARED_COMPUTATION.md) with deterministic shared preparation and independent dependent checks. Declare every required input and toolchain dependency. Use compute batch with immutable IDs, --plan and --json. Inspect failed_count, each step and returned identities even on exit zero. First test a cold run, an identical repeat, an unrelated change and a true dependency change. Compare actual executions and verdicts against an unchanged runner. Never invent a frozen host digest. Leave mutable or untrusted steps uncached. Linux --virtual requires FUSE, Bubblewrap and user namespaces. Fail closed on an unsupported host. A physical run is a distinct control. The Linux team watcher is an additional option for guarded submission and rechecking in one shared store. Keep it out of the blind feedback channel.

These are recommendations for the next session. We have not established the marginal gains of automatic integration, MCP routing or shared virtual compute in this study. Test them prospectively, one variable at a time. Preserve the predeclared wave 11 comparison before adding new interventions.
