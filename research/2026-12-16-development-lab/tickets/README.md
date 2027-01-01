# Who owns quoting after upload is dropped?

**Move D from Sam to Rae before closing I-13.** Paste still needs quoted commas. Keep the CSV reader. Stop work on the upload byte decoder alone. Jo stays accountable for trimming, with checks on both surviving entry paths.

[Before and after, with observed rows](replay.md) · [Prototype](proof.py) · [Notes](NOTES.md)

This is a constructed ticket and a tiny local parser. The stop recommendation is an inference from the declared uses. No tracker was changed.

## How to review

Compare the parent duties with the proposed assignments. Each duty with a surviving consumer needs exactly one accountable owner and a passing example **for each consuming path**. E has two checks and one owner. A second assignment to E is a duplicate. If the departing owner has several possible successors, the rewrite stops for a reviewer. The set of work to stop is the difference between required components before and after withdrawal.

A spreadsheet with stable IDs and counts catches missing and duplicate assignments. The extra information here is who still needs each behavior. That determines which absences are legitimate and which checks to rerun. A count alone treats C and D alike.

**Counterexample.** Leave paste off D in the parent. A parser that splits pasted lines at every comma passes every remaining check while turning two fields into three. Review the list of consumers before accepting retirement. No conclusion covers undeclared uses, equivalent duties under different IDs, production behavior or inputs outside these examples.

From this directory, reproduce the saved evidence using Python 3.9+ and the standard library.

```sh
python3 -B proof.py
python3 -B proof.py | diff -u replay.md -
```
