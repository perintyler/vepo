We're pausing vepo work across sessions. Please bring your work to a clean stopping point now; start nothing new.

1. For your open PR(s) on github.com/perintyler/vepo:
   - If it is finished: get an independent read-only blind review (a subagent given the code, not your conclusions, ending in `VERDICT: APPROVE` or `VERDICT: REQUEST CHANGES`), then merge only at the reviewed head with `gh pr merge N --merge --match-head-commit <sha>` once the required `CI result` check passes.
   - If it isn't finished or the review requests changes you can't finish soon: leave it open, and add a PR comment saying what is done, what is left, and any known defect. Technical content only — the repo is public.
2. Stop your background tasks and lease daemons you started. On the rented Mac (`ssh -F /Users/tyler/repos/vepo/research/rentamac/ssh_config rmac`), end your leases and stop your processes; leave other sessions' folders alone. Note in your status what you left on disk there and how big it is.
3. Write `research/2026-12-15-<your-topic>/STATUS.md` (research/ is git-ignored; check with `git check-ignore`): goal, what merged (PR numbers), what is open and why, measurements with machine, load and vepo revision, known defects, and the next three steps. Add one link line to `research/README.md`.
4. Don't edit GOAL.md. No Co-authored-by trailers. Don't push to main directly (a ruleset requires `CI result`).

Reply with: PRs merged/parked, the STATUS.md path, and anything left running.
