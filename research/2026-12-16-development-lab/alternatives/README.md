# Ask which message should win

**Review `a2 + a4` together.** They supply the two SELECTs in the final `review` field of [evidence.json](evidence.json). Keep the two regression cases below with the query. This is a constructed archive of 12 unpublished SQL edits, with the task instance drawn after freezing the archive. No real developer work was evaluated.

The inbox should skip muted messages, take the latest remaining message per thread, then return the starred winners, newest first. Hidden and unread flags have no effect in this toy inbox. Integer ids are unique and increase with arrival order. `a2` drops muted rows before grouping. `a4` tests stars after grouping. Alone, the former leaks unstarred winners and the latter leaks muted ones.

1. **A star followed by an ordinary message in one thread should return nothing.** The top keyword hit `b4` scores eight shared title words. Both useful edits score zero. `b4` passes the weak test of two stars in different threads where only the second is muted. It wrongly resurrects the older star in this case. Even combining it with `a4` preserves that mistake.
2. **Three stars in three different threads should return all three ids.** The preview alternative `a2 + c2` returns just two. It agrees with the preferred pair on every one of the 528 one- and two-message inputs. This is a counterexample to stopping when the candidates agree. [Remove a4](missing.json) and even a *unique* survivor would mislead you.

## What the prototype did

The [archive](archive.json) contains two replaceable query fragments. The [search](search.py) tried the base, 12 single edits and all 35 compatible pairs in memory with SQLite. It skipped 31 same-fragment pairs as unresolved. No single edit passed all three labeled examples.

| Decision | Queries left |
| --- | ---: |
| Weak test | 12 |
| Ordinary message and hidden star in separate threads, keep only star | 6 |
| Older star then ordinary message in one thread, keep neither | 2 |
| Separate audit of 320 three-message cases | 1 |

For each follow-up the search chose the input separating the most surviving pairs by actual output, preferring smaller inputs on ties. Only then did it ask a Python reference implementation for the expected ids. In a review those questions could go to the requirement owner. Each event in the evidence starts with its thread letter and optional flags `h` hidden, `m` muted, `u` unread or `s` starred. Positions start at id 1.

**Simplest alternative.** Read the two query fragments and place the predicates by hand. For this tiny archive that is enough. If using test history instead, a union of the individual edits' passing examples nominated eight pairs. Running those merged queries rejected six on the same examples. Discarding supersets of passing singles after the first test also loses the winner since `a2` already passed.

**Limits.** One author designed all four task variants, edits and labels. The instance draw and larger inputs were held back, with no independent human validation. Disagreement finds no shared bugs. The audit covers all five thread partitions and all muted/starred assignments for three messages with the other flags off. This offers bounded evidence only. The fixed SQL interface, trusted fixtures and enumerated pairs leave arbitrary patches, larger combinations and test isolation open.

## Replay

From the repository root containing this directory, use Python 3.9+ with SQLite. The commands only read fixtures and compare stdout.

```sh
D=research/2026-12-16-development-lab/alternatives
python3 -B "$D/search.py" | diff -u "$D/evidence.json" -
python3 -B "$D/search.py" --omit a4 | diff -u "$D/missing.json" -
```
