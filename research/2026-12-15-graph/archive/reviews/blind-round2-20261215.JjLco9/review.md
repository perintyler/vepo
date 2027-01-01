# Second independent review of the Vepo experiments

15 December 2026 • Git base `0c04464` • Installed Vepo CLI `0.1.0 (0c04464, dirty)`

Seven fresh reviewers each received one experiment and its README and helper, without prior conversation, earlier findings or other reviewers’ results. This is one AI review per experiment using the same model. Reviewers knew the experiment’s intended behavior. Each section distinguishes the baseline run from cases using changed inputs, simulated faults or altered evidence. The review concerns research probes in separate Deltas. The working copies were left unchanged.

The links in this copy point to text snapshots at the reviewed Delta IDs.

## Summary

All seven documented commands passed. Additional cases produced 17 reviewer findings across the seven experiments, including five rated high for the behavior being evaluated. The most consequential cases involved changed runtime behavior after a rename, an edit assigned to the wrong parent, order-dependent rollout evidence, missing import evidence and incomplete check observations. The check-reuse probe still executes every check. Severity here measures the risk of trusting a proposal or conclusion. These are research experiments and the review did not assess production prevalence.

## Live refactors · `exp-live-refactors` · `632350708338`

The supplied run passed with the empty-module case returning unknown. The reviewer used temporary Vepo repositories and TypeScript 5.9.3. The successful empty-module path remains untested.

- **High** — [Renaming the provider](cited/632350708338/research/experiments/live-refactors/probe.cjs.txt#L33) can change what an existing reference means. The provider declared a global `find`, defined `lookup` to return a variable initialized to “approved”, and assigned “bad” under a false condition. The sibling added a consumer and changed the condition to `typeof find === "function"`. Renaming the local declaration to `find` made the condition true. The proposal changed only the consumer relative to ordinary composition, compiled, and returned “bad” in place of “approved”. Check pre-existing bindings of the destination name before and after the rename. Until then, refuse concurrent provider edits.
- **Medium** — [Export eligibility](cited/632350708338/research/experiments/live-refactors/probe.cjs.txt#L23) accepts `export declare function lookup(): string`. The proposal compiled but the emitted module’s find export was undefined. Require an implementation body and reject ambient declarations.
- **Low** — [Import validation](cited/632350708338/research/experiments/live-refactors/probe.cjs.txt#L42) missed an unresolved sibling binding in `import { lookup, missing } from "./api"` with diagnostics suppressed by `@ts-ignore`. Validate every affected binding or narrow the documented claim.

## Review routing · `exp-review-routing` · `9ce6ef11a501`

The supplied probe passed. The reviewer exercised these cases using Python 3.14.7 and the installed CLI in disposable repositories. The review did not test publication races.

- **High** — [Declaration extraction](cited/9ce6ef11a501/research/experiments/review-routing/probe.py.txt#L33) uses `splitlines()`, which treats a form feed as a line break. Python’s AST line numbering differs. Put a line containing a form feed before three one-line functions ordered tax, price, shipping. A owns price and B owns shipping. Changing tax from 30 to 31 with price as the requested key amended A’s copy and passed the complete tree check. Extract the exact AST source spans and test ownership independently of tree equality.
- **Medium** — [The signature check](cited/9ce6ef11a501/research/experiments/review-routing/probe.py.txt#L85) stops at the first colon. Changing only the type annotation in `def price(x: int): return 11` from int to float was accepted as a body correction. Compare the whole header through the actual suite delimiter using tokens or AST positions.
- **Low** — [Line replacement](cited/9ce6ef11a501/research/experiments/review-routing/probe.py.txt#L103) routes trailing whitespace after the return expression to the body owner. The existing whitespace case appends a line at EOF. If only body edits are eligible, constrain replacements to their syntactic spans and cover inline whitespace.

## Rollout paths · `exp-rollout-paths` · `488fbd918ad7`

The supplied stateless readers passed. The reviewer reported no search discrepancies across 531,441 combinations of three-version observations, endpoints and retention bounds from one to three. Both issues appeared when changing fixture readers in temporary repositories.

- **High** — [The observation routine](cited/488fbd918ad7/research/delta_experiments.py.txt#L345) runs all writers’ messages in one reader process. A prepare reader returning zero until it saw `total_cents` passed when activate’s messages arrived first. Limiting the set to old and prepare exposed 125-cent failures for both old → prepare and prepare → prepare. Run each pair independently, then assert that adding an unrelated writer leaves the existing measurements unchanged.
- **Medium** — [Batch failure handling](cited/488fbd918ad7/research/delta_experiments.py.txt#L341) lost two independently passing edges when an old reader used `message["total"]` and raised on a different writer’s message. Isolate failures and preserve the rejected payload and exception for the affected edge. Keep incomplete observations distinct from observed incompatibility.

## Type preview · `exp-type-preview` · `1317996a7a30`

The 80 disk and virtual compiler comparisons passed on TypeScript 5.9.3. The extra cases exercised the functions with synthetic inputs in memory. Matching compiler output across hosts does not establish that a diagnostic was caused by composition.

- **High** — [Completeness detection](cited/1317996a7a30/research/experiments/type-preview/probe.cjs.txt#L9) missed a generated module exporting `Other` in place of `Generated`. TS2305 was present in all views and suppressed the composition’s TS2322. The preview returned `observed` with no additions. TS2306, TS2459 and a missing side-effect import also escaped detection. Check imported bindings, enable side-effect import checks in [the compiler settings](cited/1317996a7a30/research/experiments/ts-fixture.cjs.txt#L56), and mark incomplete evidence as unknown.
- **Medium** — [Diagnostic matching](cited/1317996a7a30/research/experiments/type-preview/probe.cjs.txt#L25) treats two identical error sites in different functions as one. A and B each independently caused one error with the same source line, span and message. AB preserved both. Counts of 0/1/1/2 led to a false composition-only report. Include enclosing declaration identity or withhold attribution when locations are ambiguous.

## Check reuse · `exp-check-reuse` · `ebecac9d659e`

The baseline passed in shadow mode, with 16 main checks executed and four disagreements in the deliberately incomplete control. No execution was skipped. The following tests used altered evidence or substituted IDs.

- **High for future reuse decisions** — [The observation parser](cited/ebecac9d659e/research/experiments/check-reuse/probe.py.txt#L86) accepts incomplete rows. Removing the result from every shipping response still let the experiment pass. A null price digest and a discovered test missing from the outcomes could also enter groups. Validate field types and digest values and require exactly the discovered tests in the results before grouping.
- **Medium** — [Aggregate assertions](cited/ebecac9d659e/research/experiments/check-reuse/probe.py.txt#L117) still passed when v21 used v20’s ID. Check all eight distinct candidate pins and verify both expected suite results for each.
- **Low** — [Success checks](cited/ebecac9d659e/research/experiments/check-reuse/probe.py.txt#L123) disappear under `PYTHONOPTIMIZE=1`. With opaque observations substituted for every check, the optimized script still reported success. Use unconditional validation or reject optimized execution.

## Queue rescue · `exp-queue-rescue` · `9f19bed3bb12`

The original runs suggested PC in three trials in two fixtures, then PCAB in 16 trials in the six-change fixture.

- **Medium** — [The queue adapter](cited/9f19bed3bb12/research/experiments/queue-rescue/probe.py.txt#L21) inspects unexpected solo failures but can miss a failure specific to the full batch. A check returning 91 only on PCX failed twice and the experiment still suggested PC. Require an explicit batch result that distinguishes an ordinary test failure or structural conflict from an unexpected error. If unavailable, verify the frozen batch separately and account for that extra execution.
- **Low** — [Confirmation and ref checks](cited/9f19bed3bb12/research/experiments/queue-rescue/probe.py.txt#L112) run inside assertions. With `PYTHONOPTIMIZE=1`, the confirmation did not run and the success message still appeared. Perform required operations unconditionally and use explicit checks, or reject optimized execution up front.

## Interaction tests · `exp-interaction-tests` · `4966d28eb55a`

The replay returned exit codes 0, 0, 0 and 17 on the base, A, B and AB. The validator rejected a wrong AB exit and a wrong assertion witness. Two altered reports still passed.

- **Medium** — [The implementation check](cited/4966d28eb55a/research/delta_experiments.py.txt#L211) skips the base ID. A row copied from A and relabeled as the base passed, as did a missing base ID. Bind the baseline to a known immutable input, for example by explicitly replaying the frozen old Delta. Keep the Git base check too.
- **Medium** — [The log check](cited/4966d28eb55a/research/delta_experiments.py.txt#L223) accepted A’s log ID on the base row and accepted a reader returning unrelated IDs. Check each returned ID against its request. For this version of Vepo, which generates separate logs per execution, reject reused log IDs across these independent runs.
