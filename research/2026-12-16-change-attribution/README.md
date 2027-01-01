# Can I undo this line now?

16 December 2026 · Private research · [Open the offline exercise](review.html) · [Read the decision trace](walkthrough.md)

**Keep separate records of what happened, what is required and what was observed.** A stable change ID can connect revisions. It cannot tell whether a shared line should stay after a policy reversal. For that, keep a versioned behavior question and the evidence that could change the answer.

In the exercise, two agents independently write `min(1, max(0, x))` for different reasons. After a decision reversal and withdrawal of the upper-limit ticket, reverting the line loses the required floor. Keeping the line violates the new decision. Removing just the upper wrapper passes all five cases. A copied expression still needs a scope decision.

Try changing the date to **At reversal · after notice**. There is no acceptable implementation until two authorities reconcile their demands. Then compare all seven alternatives with comparing only rivals of floor. Three examples separate every distinguishable pair. Two suffice to challenge the proposed rewrite. An unforeseen faulty alternative passes those questions and fails at 1. Use the questions for review, keep the complete check.

## Evidence

* [Architectures and algorithms](architecture.md) compares state arrows, first-class changes, versioned context, executable alternatives and ordinary storage. Includes propagation rules, uncertainty and the limits of inference.
* [Frozen Vepo exercise and source inspection](vepo.md) independently reproduces four published draft #50 tree hashes. A simple path and changed-line fingerprint matches all three transferred files. Whole-patch ID misses the pair. Identical method and test bytes coexist with an additional consumer, so reassess the caller before extending review.
* [Synthetic SQL records](experiments/history.sql), [search and queries](experiments/decision.py), [results](experiments/decision.json), [frozen reader](experiments/frozen.py) and [tree evidence](experiments/frozen.json) separate supplied facts from computations.
* [Search log and 34 external links](sources/README.md), [initial hypotheses and failures](notes/journal.md), [status](STATUS.md) and [brief](BRIEF.md).

## Smallest useful interface

At a selection or before code exists, save a question such as “What should public overflow return?” Attach the version of the request and an example if known. On split, record exact selected outputs and any unresolved links. At review, offer **Then**, **Now** and **What would settle this?** Keep the full diff and unassigned portions available. Show separately who requested, edited, endorsed and observed. Preserve gaps and disputes.

A conventional PR with five up-to-date examples makes exactly the same behavior decisions in the toy. That is the strongest argument against building more infrastructure. Vepo may add value by recording before-commit transformations and binding checks to their precise inputs. Demand evidence of that advantage before investing in broad capture. The surprising use is to ask the *smallest distinguishing question* instead of trying to assign percentages of ownership.

## Reproduce

Open `review.html` directly. No network or setup is needed. For the full proof run from the assigned read-only repository Slot containing commit `6b09f9c`. The neighboring `2026-12-16-split-pr` archive must retain the four patches. The default checks use only Python's standard library and read-only Git commands. Verified with Python 3.14.7 and Git 2.53.0.

```sh
R=/Users/tyler/repos/vepo/research/2026-12-16-change-attribution
python3 -B "$R/experiments/check.py"
python3 -B "$R/experiments/render.py" | cmp - "$R/review.html"
```

Without Git or the neighboring archive use `python3 -B "$R/experiments/check.py" --toy-only`. Optional [browser checks](experiments/check_view.py) use an already installed Python Playwright and Chromium, with `BROWSER_EXECUTABLE` available to select a headless shell. No installation required for the core exercise. All examples operate in memory. No live candidate builds, benchmarks, cloud activity or trial changes.

## Decisive next experiment

Blind reviewers to the known resolutions of several previously adjudicated splits. Include one duplicate origin, a late policy reversal, a deleted behavior and a new caller with unchanged implementation. Compare a current example form plus changed-line search against the same material plus versioned receipts and decision questions. Have independent owners label applicable scopes and unresolved cases ahead of time. Record wrong automatic transfers, missed obligations, warranted abstentions, unnecessary prompts and declarations requested. Withhold one plausible alternative to test whether reviewers mistake discrimination for assurance. If the form yields equally safe decisions with fewer interventions, keep the form. No remote execution is needed for the review study. Any later behavioral validation of real candidates belongs in a separately authorized environment.
