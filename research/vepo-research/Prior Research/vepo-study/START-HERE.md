# Vepo research archive

Read [the synthesis](wave10/SYNTHESIS.md) first. The top-level REPORT.md is the initial study. Later reports update the findings and branch heads. All exports are local.

## Review independently

| Change | Commit | Patch | Evidence |
|---|---|---|---|
| Fix false formatting-only checks | 2aafa86 | [Selector](wave10/selector.patch) | [Final report](wave10/REPORT.md) and [workspace log](selector.full) |
| Reduce redundant Git reads | cb38b51 | [Syntax](production.patch) | [Initial report](REPORT.md) |
| Validate measurement and queue evidence | dd410d5 | [Maintenance](wave8/clockcase.patch) | [Maintenance](wave5/REPORT.md) and [follow-up](wave8/REPORT.md) |
| Experimental tooling | ea060c4 | [Research](wave9/research.patch) | [Portfolio solver](wave9/REPORT.md) and [usage](wave9/final/README.md) |

## Replay

Start in the extracted vepo-study directory. Use a disposable environment with Git, Bash and CPython 3.13. Some exercises execute archived author code. Keep Python assertions enabled. The first two commands verify the archive and recompute the recorded comparisons without executing author submissions. The remaining commands rerun experiments. Local Vepo operations, platform-specific gates and reviewer observations are archived evidence.

    shasum -a 256 -c SHA256SUMS
    python3.13 -B wave10/reproduce.py --records-only
    python3.13 -B offline.py
    python3.13 -B meter/reproduce.py
    python3.13 -B wave3/reproduce.py
    python3.13 -B wave4/reproduce.py
    python3.13 -B wave5/reproduce.py
    python3.13 -B wave6/reproduce.py
    python3.13 -B wave7/reproduce.py
    python3.13 -B wave8/reproduce.py
    python3.13 -B wave9/reproduce.py
    python3.13 -B wave10/reproduce.py

The analysis scripts read earlier-wave results from the same directory tree. Keep the layout intact. Use the per-wave reports for eligibility rules, limitations and instructions for narrower replays.
